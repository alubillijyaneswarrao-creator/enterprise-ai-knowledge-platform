import sys
import io
import contextlib
import logging
import multiprocessing
import traceback
from typing import Dict, Any

logger = logging.getLogger(__name__)

def _worker(code: str, queue: multiprocessing.Queue):
    
    stdout_redirect = io.StringIO()
    stderr_redirect = io.StringIO()
    
    safe_builtins = {
        'abs': abs, 'all': all, 'any': any, 'bin': bin, 'bool': bool,
        'chr': chr, 'dict': dict, 'dir': dir, 'divmod': divmod,
        'enumerate': enumerate, 'filter': filter, 'float': float,
        'format': format, 'hash': hash, 'hex': hex, 'id': id,
        'int': int, 'isinstance': isinstance, 'issubclass': issubclass,
        'iter': iter, 'len': len, 'list': list, 'map': map, 'max': max,
        'min': min, 'next': next, 'oct': oct, 'ord': ord, 'pow': pow,
        'print': print, 'range': range, 'repr': repr, 'reversed': reversed,
        'round': round, 'set': set, 'slice': slice, 'sorted': sorted,
        'str': str, 'sum': sum, 'tuple': tuple, 'type': type, 'zip': zip
    }
    
    import math
    import statistics
    import json
    
    safe_globals = {
        "__builtins__": safe_builtins,
        "math": math,
        "statistics": statistics,
        "json": json
    }
    
    success = False
    output = ""
    error = ""
    
    try:
        with contextlib.redirect_stdout(stdout_redirect):
            with contextlib.redirect_stderr(stderr_redirect):
                exec(code, safe_globals)
        success = True
        output = stdout_redirect.getvalue()
        error = stderr_redirect.getvalue()
    except Exception as e:
        success = False
        output = stdout_redirect.getvalue()
        error = f"{traceback.format_exc()}\n{str(e)}"
        
    queue.put({
        "success": success,
        "output": output,
        "error": error
    })

def execute_code_securely(code: str, timeout_seconds: float = 3.0) -> Dict[str, Any]:
    
    queue = multiprocessing.Queue()
    process = multiprocessing.Process(target=_worker, args=(code, queue))
    
    try:
        process.start()
        process.join(timeout=timeout_seconds)
        
        if process.is_alive():
            process.terminate()
            process.join()
            return {
                "success": False,
                "output": "",
                "error": f"TimeoutError: Execution exceeded limit of {timeout_seconds} seconds."
            }
            
        if not queue.empty():
            return queue.get()
        else:
            return {
                "success": False,
                "output": "",
                "error": "Execution finished but no output queue returned."
            }
    except Exception as e:
        logger.error(f"Sandbox runner crash: {e}")
        return {
            "success": False,
            "output": "",
            "error": f"Internal Sandbox Error: {str(e)}"
        }