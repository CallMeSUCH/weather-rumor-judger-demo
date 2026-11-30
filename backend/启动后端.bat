@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo.
echo   气象信息判别器 · 本地完整版
echo   网页：http://127.0.0.1:8766
echo   API ：http://127.0.0.1:8766/api/health
echo   浏览器会在服务就绪后自动打开。
echo   关闭此窗口即可停止服务。
echo.
python start_web.py 8766
if errorlevel 1 (
  echo.
  echo 启动失败，请确认已安装 Python，或先用 EXE 版本。
)
pause
