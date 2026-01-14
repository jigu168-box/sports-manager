#!/usr/bin/env python3
# 最小的FastAPI应用

try:
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    
    app = FastAPI(title="体育教学辅助系统API", version="1.0.0")
    
    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {"message": "体育教学辅助系统API服务", "status": "running"}
    
    @app.get("/health")
    async def health():
        return {"status": "healthy"}
    
    if __name__ == "__main__":
        print("正在启动体育教学辅助系统后端...")
        print("API地址: http://localhost:8000")
        print("API文档: http://localhost:8000/docs")
        print("健康检查: http://localhost:8000/health")
        print("按 Ctrl+C 停止服务器")
        
        uvicorn.run(
            "minimal_app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )

except ImportError as e:
    print(f"缺少依赖包: {e}")
    print("请运行: python -m pip install fastapi uvicorn")
    exit(1)
except Exception as e:
    print(f"启动失败: {e}")
    exit(1)