# utils/logger.py
import logging
import os

# 建立 logs 資料夾
os.makedirs("logs", exist_ok=True)

# 建立 logger 實例
logger = logging.getLogger("task_logger")
logger.setLevel(logging.DEBUG)

# 建立檔案處理器（寫入 logs/task.log）
file_handler = logging.FileHandler("logs/task.log")
file_handler.setLevel(logging.DEBUG)

# 建立格式器
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
)
file_handler.setFormatter(formatter)

# 加入處理器（避免重複加）
if not logger.handlers:
    logger.addHandler(file_handler)