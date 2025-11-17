"""
EchoVerse API 主入口

FastAPI 应用初始化和配置。
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import time
import logging

from .config import settings
from .routes import router
from .models import ErrorCode, ErrorDetail


# ============================================================
# 日志配置
# ============================================================

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# ============================================================
# FastAPI 应用初始化
# ============================================================

app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)


# ============================================================
# 中间件配置
# ============================================================

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """记录所有请求"""
    start_time = time.time()

    # 处理请求
    response = await call_next(request)

    # 计算耗时
    process_time = time.time() - start_time

    # 记录日志
    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Time: {process_time:.2f}s"
    )

    return response


# ============================================================
# 全局异常处理
# ============================================================

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """处理 HTTP 异常"""
    # 检查 detail 是否已经是我们的错误格式
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        error_detail = exc.detail
    else:
        error_detail = {
            "code": ErrorCode.INTERNAL_ERROR,
            "message": str(exc.detail),
            "details": None
        }

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": error_detail
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """处理请求验证错误"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "请求参数验证失败",
                "details": exc.errors()
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """处理所有未捕获的异常"""
    logger.error(f"未处理的异常: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": ErrorCode.INTERNAL_ERROR,
                "message": "服务器内部错误",
                "details": str(exc) if settings.log_level == "DEBUG" else None
            }
        }
    )


# ============================================================
# 路由注册
# ============================================================

# 注册 API 路由
app.include_router(router)


# 根路径重定向到文档
@app.get("/", include_in_schema=False)
async def root():
    """重定向到 API 文档"""
    return RedirectResponse(url="/docs")


# ============================================================
# 启动事件
# ============================================================

@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    logger.info("=" * 60)
    logger.info(f"🎵 {settings.api_title} v{settings.api_version}")
    logger.info("=" * 60)
    logger.info(f"📡 服务地址: http://{settings.api_host}:{settings.api_port}")
    logger.info(f"📚 API 文档: http://{settings.api_host}:{settings.api_port}/docs")
    logger.info(f"📁 上传目录: {settings.upload_dir}")
    logger.info(f"📊 文件大小限制: {settings.max_file_size_mb}MB")
    logger.info(f"🎙️  支持格式: {', '.join([fmt.replace('.', '') for fmt in settings.supported_formats])}")
    logger.info("=" * 60)

    # 确保上传目录存在
    settings.ensure_upload_dir()


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    logger.info("🛑 服务正在关闭...")


# ============================================================
# 运行入口（用于开发）
# ============================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level=settings.log_level.lower()
    )
