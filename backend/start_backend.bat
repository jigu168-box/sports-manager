@echo off
echo 正在启动体育教学辅助系统后端...
echo.

echo 检查Python环境...
python --version
if errorlevel 1 (
    echo Python未安装或不在PATH中
    pause
    exit /b 1
)

echo.
echo 检查pip...
python -m pip --version
if errorlevel 1 (
    echo pip不可用
    pause
    exit /b 1
)

echo.
echo 安装依赖包...
python -m pip install fastapi uvicorn sqlalchemy pydantic python-jose passlib bcrypt
if errorlevel 1 (
    echo 依赖包安装失败
    pause
    exit /b 1
)

echo.
echo 启动服务器...
python -c "
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title='体育教学辅助系统API')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173', 'http://localhost:3000'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.get('/')
def root():
    return {'message': '体育教学辅助系统API服务', 'status': 'running'}

@app.get('/health')
def health():
    return {'status': 'healthy'}

if __name__ == '__main__':
    print('API地址: http://localhost:8000')
    print('API文档: http://localhost:8000/docs')
    print('按 Ctrl+C 停止服务器')
    uvicorn.run(app, host='0.0.0.0', port=8000, reload=True)
"

pause