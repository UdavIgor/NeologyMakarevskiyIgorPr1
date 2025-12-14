from pydantic import BaseModel, Field
from typing import Dict, Literal


class OperationRequest(BaseModel):
    """Модель для базовых операций"""
    a: float = Field(..., description="Первый операнд")
    b: float = Field(..., description="Второй операнд")


class ExpressionRequest(BaseModel):
    """Модель для операции с двумя операндами"""
    a: float = Field(..., description="Первый операнд")
    op: Literal['+', '-', '*', '/'] = Field(..., description="Операция")
    b: float = Field(..., description="Второй операнд")


class ParseExpressionRequest(BaseModel):
    """Модель для парсинга строкового выражения"""
    expression: str = Field(..., description="Строковое выражение, например: (a+b)*c + (d - e)/(f-g)")
    variables: Dict[str, float] = Field(..., description="Словарь значений переменных, например: {'a': 1, 'b': 2, 'c': 3}")


class ViewExpressionRequest(BaseModel):
    """Модель для просмотра выражения"""
    expression: str = Field(..., description="Строковое выражение")
    variables: Dict[str, float] = Field(..., description="Словарь значений переменных")


class ExecuteExpressionRequest(BaseModel):
    """Модель для выполнения выражения"""
    expression: str = Field(..., description="Строковое выражение")
    variables: Dict[str, float] = Field(..., description="Словарь значений переменных")


class ResultResponse(BaseModel):
    """Стандартный ответ с результатом"""
    result: float = Field(..., description="Результат вычисления")


class ExpressionViewResponse(BaseModel):
    """Ответ с представлением выражения"""
    expression: str = Field(..., description="Нормализованное представление выражения")
    variables: Dict[str, float] = Field(..., description="Используемые переменные")

