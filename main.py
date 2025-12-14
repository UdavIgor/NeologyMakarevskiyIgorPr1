"""
FastAPI приложение для работы с калькулятором.
Реализует API для базовых операций и работы с математическими выражениями.
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from models import (
    OperationRequest,
    ExpressionRequest,
    ParseExpressionRequest,
    ViewExpressionRequest,
    ExecuteExpressionRequest,
    ResultResponse,
    ExpressionViewResponse
)
from calculator import (
    Calculator,
    CalculatorError,
    DivisionByZeroError,
    InvalidExpressionError
)

app = FastAPI(
    title="Calculator API",
    description="API для выполнения математических операций и работы с выражениями",
    version="1.0.0"
)


@app.exception_handler(CalculatorError)
async def calculator_error_handler(request, exc: CalculatorError):
    """Обработчик ошибок калькулятора"""
    if isinstance(exc, DivisionByZeroError):
        return JSONResponse(
            status_code=400,
            content={"error": "Division by zero", "message": str(exc)}
        )
    elif isinstance(exc, InvalidExpressionError):
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid expression", "message": str(exc)}
        )
    return JSONResponse(
        status_code=400,
        content={"error": "Calculator error", "message": str(exc)}
    )


@app.post("/add", response_model=ResultResponse, tags=["Базовые операции"])
async def add(request: OperationRequest):
    """
    Сложение двух чисел.
    
    - **a**: Первое число
    - **b**: Второе число
    """
    result = Calculator.add(request.a, request.b)
    return ResultResponse(result=result)


@app.post("/subtract", response_model=ResultResponse, tags=["Базовые операции"])
async def subtract(request: OperationRequest):
    """
    Вычитание двух чисел.
    
    - **a**: Уменьшаемое
    - **b**: Вычитаемое
    """
    result = Calculator.subtract(request.a, request.b)
    return ResultResponse(result=result)


@app.post("/multiply", response_model=ResultResponse, tags=["Базовые операции"])
async def multiply(request: OperationRequest):
    """
    Умножение двух чисел.
    
    - **a**: Первый множитель
    - **b**: Второй множитель
    """
    result = Calculator.multiply(request.a, request.b)
    return ResultResponse(result=result)


@app.post("/divide", response_model=ResultResponse, tags=["Базовые операции"])
async def divide(request: OperationRequest):
    """
    Деление двух чисел.
    
    - **a**: Делимое
    - **b**: Делитель
    
    Вызывает ошибку при делении на ноль.
    """
    try:
        result = Calculator.divide(request.a, request.b)
        return ResultResponse(result=result)
    except DivisionByZeroError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/operation", response_model=ResultResponse, tags=["Выражения"])
async def operation(request: ExpressionRequest):
    """
    Выполнение операции над двумя операндами.
    
    - **a**: Первый операнд
    - **op**: Операция ('+', '-', '*', '/')
    - **b**: Второй операнд
    """
    try:
        result = Calculator.operation(request.a, request.op, request.b)
        return ResultResponse(result=result)
    except CalculatorError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/parse-expression", response_model=ResultResponse, tags=["Выражения"])
async def parse_expression(request: ParseExpressionRequest):
    """
    Парсинг и вычисление строкового выражения.
    
    Поддерживает:
    - Базовые операции: +, -, *, /
    - Скобки для изменения порядка операций
    - Переменные (значения передаются в словаре variables)
    
    Пример:
    - expression: "(a+b)*c + (d - e)/(f-g)"
    - variables: {"a": 1, "b": 2, "c": 3, "d": 10, "e": 4, "f": 5, "g": 1}
    """
    try:
        result = Calculator.parse_expression(request.expression, request.variables)
        return ResultResponse(result=result)
    except CalculatorError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/view-expression", response_model=ExpressionViewResponse, tags=["Выражения"])
async def view_expression(request: ViewExpressionRequest):
    """
    Просмотр нормализованного представления выражения.
    
    Заменяет переменные на их значения и возвращает выражение с подставленными числами.
    
    - **expression**: Строковое выражение
    - **variables**: Словарь значений переменных
    """
    try:
        normalized = Calculator.view_expression(request.expression, request.variables)
        return ExpressionViewResponse(expression=normalized, variables=request.variables)
    except CalculatorError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/execute-expression", response_model=ResultResponse, tags=["Выражения"])
async def execute_expression(request: ExecuteExpressionRequest):
    """
    Выполнение выражения и получение результата.
    
    - **expression**: Строковое выражение
    - **variables**: Словарь значений переменных
    """
    try:
        result = Calculator.execute_expression(request.expression, request.variables)
        return ResultResponse(result=result)
    except CalculatorError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/", tags=["Информация"])
async def root():
    """Корневой endpoint с информацией об API"""
    return {
        "message": "Calculator API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "basic_operations": ["/add", "/subtract", "/multiply", "/divide"],
            "expressions": ["/operation", "/parse-expression", "/view-expression", "/execute-expression"]
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

