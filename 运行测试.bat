@echo off
chcp 65001 >nul
echo ============================================================
echo MetaFuzz-LM 性能测试
echo ============================================================
echo.

echo 运行快速演示测试（不依赖API）...
python demo_test.py

echo.
echo 按任意键退出...
pause >nul

