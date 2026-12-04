/*!
 * crt-audio.js - minimal Scratch-compatible audio engine for the offline player
 *
 * WHY THIS FILE EXISTS
 * The scratch-vm bundle shipped with this player does not contain an
 * AudioEngine (scratch-audio is an external module in that build). When no
 * engine is attached, scratch-vm quietly skips every sound:
 *   loadSoundFromAsset() -> "No audio engine present; cannot load sound asset"
 * so the game loads and plays fine but is completely silent.
 *
 * This file implements just the surface scratch-vm calls:
 *   runtime.attachAudioEngine(engine)
 *   engine.audioContext / currentTime / DECAY_DURATION
 *   engine.getInputNode()          -> GainNode (master)
 *   engine.createBank()            -> SoundBank
 *   engine.decodeSoundPlayer()     -> Promise<SoundPlayer>
 *   engine.getLoudness()           -> -1 (no mic)
 *   bank.playSound / stop / stopAllSounds / setEffects / addSoundPlayer
 *        / getSoundPlayer / dispose
 *   player.play / stop / take / connect / finished / setPlaybackRate
 *        / id / isPlaying / isStarting
 *
 * WAV (PCM 8/16/24/32 bit and float32, mono or stereo, any rate) is decoded
 * in JS and resampled to the AudioContext rate, so playback never depends on
 * the browser's decodeAudioData (which can hang). Anything else falls back to
 * decodeAudioData with a timeout and then to silence, so a bad asset can never
 * stall project loading.
 */
(function (global) {
    'use strict';

    var DECAY_DURATION = 0.025;
    var DECAY_WAIT = 0.05;
    var ALL_TARGETS = '*';
    var DECODE_TIMEOUT = 4000;
    var uidCounter = 0;

    function uid() {
        uidCounter += 1;
        return 'snd' + uidCounter + '_' + Math.random().toString(36).slice(2, 10);
    }

    function logWarn() {
        if (global.console && global.console.warn) {
            global.console.warn.apply(global.console,
                ['[crt-audio]'].concat(Array.prototype.slice.call(arguments)));
        }
    }

    function toArrayBuffer(data) {
        if (!data) return null;
        if (data instanceof ArrayBuffer) return data;
        if (ArrayBuffer.isView(data)) {
            return data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength);
        }
        if (typeof data.length === 'number') {
            var copy = new Uint8Array(data.length);
            copy.set(data);
            return copy.buffer;
        }
        return null;
    }

    function tagAt(view, offset) {
        return String.fromCharCode(view.getUint8(offset), view.getUint8(offset + 1),
            view.getUint8(offset + 2), view.getUint8(offset + 3));
    }

    /* ------------------------------------------------------------- WAV --- */

    function parseWav(buffer) {
        var view = new DataView(buffer);
        if (view.byteLength < 44) return null;
        if (tagAt(view, 0) !== 'RIFF' || tagAt(view, 8) !== 'WAVE') return null;

        var fmt = null;
        var dataOffset = -1;
        var dataLength = 0;
        var offset = 12;

        while (offset + 8 <= view.byteLength) {
            var id = tagAt(view, offset);
            var size = view.getUint32(offset + 4, true);
            var body = offset + 8;
            if (body > view.byteLength) break;
            if (body + size > view.byteLength) size = view.byteLength - body;

            if (id === 'fmt ' && size >= 16) {
                fmt = {
                    format: view.getUint16(body, true),
                    channels: view.getUint16(body + 2, true),
                    sampleRate: view.getUint32(body + 4, true),
                    bits: view.getUint16(body + 14, true)
                };
                if (fmt.format === 0xFFFE && size >= 26) {
                    fmt.format = view.getUint16(body + 24, true);
                }
            } else if (id === 'data') {
                dataOffset = body;
                dataLength = size;
                if (fmt) break;
            }

            if (size === 0 && id !== 'data') break;
            offset = body + size + (size & 1);
        }

        if (!fmt || dataOffset < 0 || !fmt.sampleRate || !fmt.channels) return null;
        return {
            format: fmt.format,
            channels: Math.min(fmt.channels, 2),
            declaredChannels: fmt.channels,
            sampleRate: fmt.sampleRate,
            bits: fmt.bits,
            dataOffset: dataOffset,
            dataLength: dataLength
        };
    }

    function readSample(view, offset, bits, format) {
        if (format === 3 && bits === 32) return view.getFloat32(offset, true);
        if (bits === 8) return (view.getUint8(offset) - 128) / 128;
        if (bits === 16) return view.getInt16(offset, true) / 32768;
        if (bits === 24) {
            var b0 = view.getUint8(offset);
            var b1 = view.getUint8(offset + 1);
            var b2 = view.getInt8(offset + 2);
            return ((b2 << 16) | (b1 << 8) | b0) / 8388608;
        }
        if (bits === 32) return view.getInt32(offset, true) / 2147483648;
        return 0;
    }

    function decodeWav(audioContext, buffer) {
        var info = parseWav(buffer);
        if (!info) return null;
        if (info.format !== 1 && info.format !== 3) return null;
        if ([8, 16, 24, 32].indexOf(info.bits) === -1) return null;

        var bytesPerSample = info.bits >> 3;
        var frameSize = bytesPerSample * info.declaredChannels;
        var sourceFrames = Math.floor(info.dataLength / frameSize);
        if (sourceFrames <= 0) return null;

        var view = new DataView(buffer);
        var targetRate = audioContext.sampleRate || info.sampleRate;
        var ratio = info.sampleRate / targetRate;
        var targetFrames = Math.max(1, Math.round(sourceFrames / ratio));

        var out = audioContext.createBuffer(info.channels, targetFrames, targetRate);
        var base = info.dataOffset;

        for (var channel = 0; channel < info.channels; channel++) {
            var data = out.getChannelData(channel);
            var channelOffset = channel * bytesPerSample;
            for (var i = 0; i < targetFrames; i++) {
                var position = i * ratio;
                var index = Math.floor(position);
                if (index >= sourceFrames) index = sourceFrames - 1;
                var next = index + 1 < sourceFrames ? index + 1 : index;
                var frac = position - index;
                var a = readSample(view, base + index * frameSize + channelOffset,
                    info.bits, info.format);
                var b = readSample(view, base + next * frameSize + channelOffset,
                    info.bits, info.format);
                data[i] = a + (b - a) * frac;
            }
        }
        return out;
    }

    function decodeWithBrowser(audioContext, buffer) {
        return new Promise(function (resolve, reject) {
            var settled = false;
            var timer = setTimeout(function () {
                if (settled) return;
                settled = true;
                reject(new Error('decodeAudioData timed out'));
            }, DECODE_TIMEOUT);

            function finish(fn, value) {
                if (settled) return;
                settled = true;
                clearTimeout(timer);
                fn(value);
            }

            try {
                if (audioContext.decodeAudioData.length === 1) {
                    audioContext.decodeAudioData(buffer).then(function (decoded) {
                        finish(resolve, decoded);
                    }, function (err) {
                        finish(reject, err);
                    });
                } else {
                    audioContext.decodeAudioData(buffer, function (decoded) {
                        finish(resolve, decoded);
                    }, function (err) {
                        finish(reject, err);
                    });
                }
            } catch (err) {
                finish(reject, err);
            }
        });
    }

    /* ---------------------------------------------------------- Player --- */

    function SoundPlayer(engine, data) {
        this.id = (data && data.id) || uid();
        this.audioEngine = engine;
        this.buffer = (data && data.buffer) || null;
        this.outputNode = null;
        this.gainNode = null;
        this.pannerNode = null;
        this.target = null;
        this.isPlaying = false;
        this.startingUntil = 0;
        this.playbackRate = 1;
        this.pendingVolume = 100;
        this.pendingPan = 0;
        this._listeners = {play: [], stop: []};
        this._watchdog = null;
    }

    SoundPlayer.prototype._emit = function (name) {
        var list = this._listeners[name];
        if (!list || !list.length) return;
        this._listeners[name] = [];
        for (var i = 0; i < list.length; i++) {
            try {
                list[i]();
            } catch (err) {
                logWarn('listener threw', err);
            }
        }
    };

    SoundPlayer.prototype.once = function (name, handler) {
        if (this._listeners[name]) this._listeners[name].push(handler);
        return this;
    };

    SoundPlayer.prototype.on = function (name, handler) {
        return this.once(name, handler);
    };

    Object.defineProperty(SoundPlayer.prototype, 'isStarting', {
        get: function () {
            return this.isPlaying &&
                this.startingUntil > this.audioEngine.currentTime;
        }
    });

    SoundPlayer.prototype._clearWatchdog = function () {
        if (this._watchdog !== null) {
            global.clearTimeout(this._watchdog);
            this._watchdog = null;
        }
    };

    /**
     * Finish playback from the buffer duration instead of trusting "ended".
     *
     * Where there is no real output device (headless, some remote sessions)
     * the ended event never fires. Then "play sound until done" waits forever
     * and the sprite freezes mid-animation. This watchdog always reports the
     * sound finished; if "ended" already fired it quietly does nothing.
     */
    SoundPlayer.prototype._armWatchdog = function (source) {
        var self = this;
        this._clearWatchdog();
        if (!this.buffer || !this.buffer.duration) return;

        var rate = this.playbackRate > 0 ? this.playbackRate : 1;
        var ms = Math.ceil((this.buffer.duration / rate) * 1000) + 150;
        if (!isFinite(ms) || ms <= 0) return;

        this._watchdog = global.setTimeout(function () {
            self._watchdog = null;
            if (self.outputNode === source) {
                self.outputNode = null;
                self.isPlaying = false;
                self.startingUntil = 0;
                self._emit('stop');
            }
        }, ms);
    };

    SoundPlayer.prototype._ensureNodes = function () {
        var context = this.audioEngine.audioContext;
        if (!context) return;

        if (!this.gainNode) {
            this.gainNode = context.createGain();
            this.gainNode.gain.value = this.pendingVolume / 100;
        }
        if (!this.pannerNode) {
            if (typeof context.createStereoPanner === 'function') {
                this.pannerNode = context.createStereoPanner();
                this.pannerNode.pan.value = this.pendingPan / 100;
            } else {
                this.pannerNode = context.createGain();
            }
        }

        try {
            this.gainNode.disconnect();
        } catch (err) { /* not connected yet */ }
        this.gainNode.connect(this.pannerNode);

        try {
            this.pannerNode.disconnect();
        } catch (err) { /* not connected yet */ }
        if (this.target) this.pannerNode.connect(this.target.getInputNode());
    };

    SoundPlayer.prototype.connect = function (target) {
        this.target = target;
        this._ensureNodes();
        return this;
    };

    SoundPlayer.prototype.play = function () {
        var engine = this.audioEngine;
        var context = engine.audioContext;
        if (!context || !this.buffer) return this;

        if (this.isStarting) {
            this._emit('play');
            return this;
        }
        if (this.isPlaying) this.stopImmediately();

        if (this._resetTimer !== null) {
            global.clearTimeout(this._resetTimer);
            this._resetTimer = null;
        }

        this._ensureNodes();

        var source = context.createBufferSource();
        source.buffer = this.buffer;
        source.playbackRate.value = this.playbackRate;

        var self = this;
        source.onended = function () {
            if (self.outputNode === source) {
                self.outputNode = null;
                self.isPlaying = false;
                self.startingUntil = 0;
                self._emit('stop');
            }
        };

        source.connect(this.gainNode);
        this.outputNode = source;

        try {
            this.gainNode.gain.cancelScheduledValues(context.currentTime);
            this.gainNode.gain.setValueAtTime(this.pendingVolume / 100, context.currentTime);
            source.start();
        } catch (err) {
            logWarn('could not start playback', err);
            this.outputNode = null;
            this.isPlaying = false;
            return this;
        }

        this.isPlaying = true;
        this.startingUntil = context.currentTime + DECAY_DURATION;
        this._armWatchdog(source);
        this._emit('play');
        return this;
    };

    SoundPlayer.prototype.stop = function () {
        if (!this.isPlaying) return this;
        this._clearWatchdog();

        var context = this.audioEngine.audioContext;
        var source = this.outputNode;
        var self = this;

        this.isPlaying = false;
        this.startingUntil = 0;
        this.outputNode = null;

        if (source && this.gainNode && context) {
            try {
                var now = context.currentTime;
                this.gainNode.gain.cancelScheduledValues(now);
                this.gainNode.gain.setValueAtTime(this.gainNode.gain.value, now);
                this.gainNode.gain.linearRampToValueAtTime(0, now + DECAY_DURATION);
                source.stop(now + DECAY_DURATION);
            } catch (err) {
                logWarn('could not stop playback', err);
            }
        }

        if (this.gainNode) {
            this._resetTimer = global.setTimeout(function () {
                self._resetTimer = null;
                if (!self.gainNode) return;
                self.gainNode.gain.cancelScheduledValues(context.currentTime);
                self.gainNode.gain.setValueAtTime(self.pendingVolume / 100, context.currentTime);
            }, Math.ceil((DECAY_DURATION + 0.01) * 1000));
        }

        this._emit('stop');
        return this;
    };

    SoundPlayer.prototype.stopImmediately = function () {
        if (!this.isPlaying) return this;
        this._clearWatchdog();
        var source = this.outputNode;
        this.isPlaying = false;
        this.startingUntil = 0;
        this.outputNode = null;
        if (source) {
            try {
                source.stop();
            } catch (err) {
                logWarn('could not stop immediately', err);
            }
        }
        this._emit('stop');
        return this;
    };

    SoundPlayer.prototype.take = function () {
        var taken = new SoundPlayer(this.audioEngine, {id: this.id, buffer: this.buffer});
        taken.playbackRate = this.playbackRate;
        taken.pendingVolume = this.pendingVolume;
        taken.pendingPan = this.pendingPan;

        if (this.isPlaying) {
            taken.gainNode = this.gainNode;
            taken.pannerNode = this.pannerNode;
            taken.target = this.target;
            taken.outputNode = this.outputNode;
            taken.isPlaying = true;
            taken.startingUntil = this.startingUntil;
            taken._listeners = this._listeners;
            taken._watchdog = this._watchdog;
            this._watchdog = null;

            var self = taken;
            var source = taken.outputNode;
            if (source) {
                source.onended = function () {
                    if (self.outputNode === source) {
                        self.outputNode = null;
                        self.isPlaying = false;
                        self.startingUntil = 0;
                        self._emit('stop');
                    }
                };
            }
            this._clearWatchdog();
            this._listeners = {play: [], stop: []};
        }

        this.isPlaying = false;
        this.startingUntil = 0;
        this.outputNode = null;
        this.gainNode = null;
        this.pannerNode = null;
        this.target = null;
        return taken;
    };

    SoundPlayer.prototype.finished = function () {
        if (!this.isPlaying) return Promise.resolve();
        var self = this;
        return new Promise(function (resolve) {
            self.once('stop', resolve);
        });
    };

    SoundPlayer.prototype.setPlaybackRate = function (value) {
        this.playbackRate = value;
        if (this.outputNode && this.outputNode.playbackRate) {
            this.outputNode.playbackRate.value = value;
        }
    };

    SoundPlayer.prototype.setVolume = function (volume) {
        this.pendingVolume = Math.max(0, Math.min(100, volume));
        if (this.gainNode && this.audioEngine.audioContext) {
            var now = this.audioEngine.audioContext.currentTime;
            try {
                this.gainNode.gain.setTargetAtTime(this.pendingVolume / 100, now + DECAY_WAIT, DECAY_DURATION);
            } catch (err) {
                logWarn('could not set volume', err);
            }
        }
    };

    SoundPlayer.prototype.setPan = function (pan) {
        this.pendingPan = Math.max(-100, Math.min(100, pan));
        if (this.pannerNode && this.pannerNode.pan && this.audioEngine.audioContext) {
            var now = this.audioEngine.audioContext.currentTime;
            try {
                this.pannerNode.pan.setTargetAtTime(this.pendingPan / 100, now + DECAY_WAIT, DECAY_DURATION);
            } catch (err) {
                logWarn('could not set pan', err);
            }
        }
    };

    SoundPlayer.prototype.dispose = function () {
        this._clearWatchdog();
        this.stopImmediately();
        if (this._resetTimer !== null) {
            global.clearTimeout(this._resetTimer);
            this._resetTimer = null;
        }
        if (this.gainNode) {
            try { this.gainNode.disconnect(); } catch (err) { /* gone */ }
        }
        if (this.pannerNode) {
            try { this.pannerNode.disconnect(); } catch (err) { /* gone */ }
        }
        this.outputNode = null;
        this.gainNode = null;
        this.pannerNode = null;
        this.target = null;
    };

    /* -------------------------------------------------- target effects --- */

    function applyTargetEffects(player, target) {
        if (!target) return;
        var volume = typeof target.volume === 'number' ? target.volume : 100;
        var effects = target.soundEffects || {};

        if (typeof effects.volume === 'number') volume = volume * effects.volume / 100;
        player.setVolume(volume);

        if (typeof effects.pan === 'number') player.setPan(effects.pan);
        player.setPlaybackRate(typeof effects.pitch === 'number' ?
            Math.pow(2, (effects.pitch / 10) / 12) : 1);
    }

    /* -------------------------------------------------------- SoundBank --- */

    function SoundBank(engine) {
        this.audioEngine = engine;
        this.soundPlayers = {};
        this.playerTargets = new Map();
        this.outputNode = engine.audioContext.createGain();
        this.outputNode.gain.value = 1;
        this.outputNode.connect(engine.getInputNode());
    }

    SoundBank.prototype.getInputNode = function () {
        return this.outputNode;
    };

    SoundBank.prototype.addSoundPlayer = function (player) {
        this.soundPlayers[player.id] = player;
        player.connect(this);
        return player;
    };

    SoundBank.prototype.getSoundPlayer = function (soundId) {
        var player = this.soundPlayers[soundId];
        if (!player) logWarn('missing sound in bank:', soundId);
        return player;
    };

    SoundBank.prototype.playSound = function (target, soundId) {
        var player = this.soundPlayers[soundId];
        if (!player) return Promise.resolve();

        this.playerTargets.set(soundId, target);
        applyTargetEffects(player, target);
        player.connect(this);
        player.play();
        return player.finished();
    };

    SoundBank.prototype.setEffects = function (target) {
        var self = this;
        this.playerTargets.forEach(function (playerTarget, key) {
            if (playerTarget !== target) return;
            var player = self.soundPlayers[key];
            if (player) applyTargetEffects(player, target);
        });
    };

    SoundBank.prototype.setEffectsFromTarget = function (target) {
        this.setEffects(target);
    };

    SoundBank.prototype.stop = function (target, soundId) {
        if (this.playerTargets.get(soundId) !== target) return;
        var player = this.soundPlayers[soundId];
        if (player) player.stop();
    };

    SoundBank.prototype.stopAllSounds = function (target) {
        var self = this;
        var key = target === undefined ? ALL_TARGETS : target;
        this.playerTargets.forEach(function (playerTarget, soundId) {
            if (key !== ALL_TARGETS && playerTarget !== key) return;
            var player = self.soundPlayers[soundId];
            if (player) player.stop();
        });
    };

    SoundBank.prototype.dispose = function () {
        var self = this;
        this.playerTargets.clear();
        Object.keys(this.soundPlayers).forEach(function (id) {
            self.soundPlayers[id].dispose();
        });
        this.soundPlayers = {};
        try { this.outputNode.disconnect(); } catch (err) { /* gone */ }
    };

    /* ----------------------------------------------------- AudioEngine --- */

    function AudioEngine(audioContext) {
        if (!(this instanceof AudioEngine)) return new AudioEngine(audioContext);

        var Context = global.AudioContext || global.webkitAudioContext;
        this.audioContext = audioContext || (Context ? new Context() : null);
        this.audioBuffers = {};
        this.loudness = null;

        if (!this.audioContext) {
            logWarn('Web Audio is not available in this browser');
            return;
        }

        this.inputNode = this.audioContext.createGain();
        this.inputNode.gain.value = 1;
        this.inputNode.connect(this.audioContext.destination);
    }

    AudioEngine.prototype.isReady = function () {
        return !!this.audioContext;
    };

    AudioEngine.prototype.getInputNode = function () {
        return this.inputNode;
    };

    AudioEngine.prototype.resume = function () {
        var self = this;
        if (!this.audioContext) return Promise.resolve(false);
        if (this.audioContext.state === 'running') return Promise.resolve(true);
        try {
            return this.audioContext.resume().then(function () {
                return self.audioContext.state === 'running';
            }, function () {
                return false;
            });
        } catch (err) {
            logWarn('could not resume audio', err);
            return Promise.resolve(false);
        }
    };

    AudioEngine.prototype.setMasterVolume = function (value) {
        if (!this.inputNode) return;
        var now = this.audioContext.currentTime;
        this.inputNode.gain.setTargetAtTime(
            Math.max(0, Math.min(1, value)), now, DECAY_DURATION);
    };

    AudioEngine.prototype.getLoudness = function () {
        return -1;
    };

    AudioEngine.prototype.createBank = function () {
        return new SoundBank(this);
    };

    AudioEngine.prototype.createEffectChain = function () {
        return this.createBank();
    };

    AudioEngine.prototype.decodeSoundPlayer = function (sound) {
        var self = this;
        return this._decodeSound(sound).then(function (buffer) {
            return new SoundPlayer(self, {id: uid(), buffer: buffer});
        });
    };

    AudioEngine.prototype.decodeSound = function (sound) {
        var self = this;
        return this._decodeSound(sound).then(function (buffer) {
            var id = uid();
            self.audioBuffers[id] = buffer;
            return id;
        });
    };

    AudioEngine.prototype._emptySound = function () {
        return this.audioContext.createBuffer(1, 1, this.audioContext.sampleRate);
    };

    AudioEngine.prototype._decodeSound = function (sound) {
        var self = this;
        if (!this.audioContext) return Promise.resolve(null);

        var raw = toArrayBuffer(sound && sound.data);
        if (!raw || !raw.byteLength) return Promise.resolve(this._emptySound());

        var decoded = null;
        try {
            decoded = decodeWav(this.audioContext, raw);
        } catch (err) {
            logWarn('wav decode failed', err);
        }
        if (decoded) return Promise.resolve(decoded);

        return decodeWithBrowser(this.audioContext, raw.slice(0)).catch(function (err) {
            logWarn('could not decode audio, using silence:', err && err.message);
            return self._emptySound();
        });
    };

    AudioEngine.prototype.DECAY_DURATION = DECAY_DURATION;
    Object.defineProperty(AudioEngine.prototype, 'currentTime', {
        get: function () {
            return this.audioContext ? this.audioContext.currentTime : 0;
        }
    });

    global.CRTAudioEngine = AudioEngine;
    if (typeof global.AudioEngine === 'undefined') global.AudioEngine = AudioEngine;
}(typeof window !== 'undefined' ? window : this));
