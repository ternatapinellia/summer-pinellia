@echo off
chcp 936 >nul
cd /d "%~dp0"
echo 正在把 PET_THAT_CRT.sb3 重新打包成 PET_THAT_CRT.html ...
"C:\Python310\python.exe" "%~dp0repack_player.py"
if errorlevel 1 (
  echo.
  echo 打包失败，请看上面的报错。
) else (
  echo.
  echo 完成。双击 PET_THAT_CRT.html 即可开玩。
)
pause
