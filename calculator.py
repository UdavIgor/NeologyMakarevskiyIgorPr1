"""
Модуль для вычисления математических выражений.
Реализует парсинг и вычисление выражений с поддержкой скобок и приоритета операций.
"""
import re
from typing import Dict, List, Union


class CalculatorError(Exception):
    """Базовое исключение для ошибок калькулятора"""
    pass


class DivisionByZeroError(CalculatorError):
    """Ошибка деления на ноль"""
    pass


class InvalidExpressionError(CalculatorError):
    """Ошибка некорректного выражения"""
    pass


class ExpressionParser:
    """Парсер математических выражений"""
    
    def __init__(self, expression: str, variables: Dict[str, float]):
        self.expression = expression.strip()
        self.variables = variables
        self.pos = 0
        
    def parse(self) -> float:
        """Парсит и вычисляет выражение"""
        try:
            result = self._parse_expression()
            if self.pos < len(self.expression):
                raise InvalidExpressionError(f"Неожиданный символ в позиции {self.pos}: '{self.expression[self.pos]}'")
            return result
        except Exception as e:
            if isinstance(e, CalculatorError):
                raise
            raise InvalidExpressionError(f"Ошибка парсинга выражения: {str(e)}")
    
    def _skip_whitespace(self):
        """Пропускает пробелы"""
        while self.pos < len(self.expression) and self.expression[self.pos].isspace():
            self.pos += 1
    
    def _parse_expression(self) -> float:
        """Парсит выражение (уровень сложения/вычитания)"""
        self._skip_whitespace()
        result = self._parse_term()
        
        while self.pos < len(self.expression):
            self._skip_whitespace()
            if self.pos >= len(self.expression):
                break
                
            op = self.expression[self.pos]
            if op == '+':
                self.pos += 1
                self._skip_whitespace()
                result += self._parse_term()
            elif op == '-':
                self.pos += 1
                self._skip_whitespace()
                result -= self._parse_term()
            else:
                break
                
        return result
    
    def _parse_term(self) -> float:
        """Парсит терм (уровень умножения/деления)"""
        self._skip_whitespace()
        result = self._parse_factor()
        
        while self.pos < len(self.expression):
            self._skip_whitespace()
            if self.pos >= len(self.expression):
                break
                
            op = self.expression[self.pos]
            if op == '*':
                self.pos += 1
                self._skip_whitespace()
                result *= self._parse_factor()
            elif op == '/':
                self.pos += 1
                self._skip_whitespace()
                divisor = self._parse_factor()
                if divisor == 0:
                    raise DivisionByZeroError("Деление на ноль")
                result /= divisor
            else:
                break
                
        return result
    
    def _parse_factor(self) -> float:
        """Парсит фактор (число, переменная или выражение в скобках)"""
        self._skip_whitespace()
        
        if self.pos >= len(self.expression):
            raise InvalidExpressionError("Неожиданный конец выражения")
        
        # Обработка унарного минуса
        if self.expression[self.pos] == '-':
            self.pos += 1
            self._skip_whitespace()
            return -self._parse_factor()
        
        # Обработка унарного плюса
        if self.expression[self.pos] == '+':
            self.pos += 1
            self._skip_whitespace()
        
        # Скобки
        if self.expression[self.pos] == '(':
            self.pos += 1
            result = self._parse_expression()
            self._skip_whitespace()
            if self.pos >= len(self.expression) or self.expression[self.pos] != ')':
                raise InvalidExpressionError("Ожидалась закрывающая скобка")
            self.pos += 1
            return result
        
        # Число
        if self.expression[self.pos].isdigit() or self.expression[self.pos] == '.':
            return self._parse_number()
        
        # Переменная
        if self.expression[self.pos].isalpha() or self.expression[self.pos] == '_':
            return self._parse_variable()
        
        raise InvalidExpressionError(f"Неожиданный символ: '{self.expression[self.pos]}'")
    
    def _parse_number(self) -> float:
        """Парсит число"""
        start = self.pos
        while self.pos < len(self.expression) and (self.expression[self.pos].isdigit() or self.expression[self.pos] == '.'):
            self.pos += 1
        
        try:
            return float(self.expression[start:self.pos])
        except ValueError:
            raise InvalidExpressionError(f"Некорректное число: '{self.expression[start:self.pos]}'")
    
    def _parse_variable(self) -> float:
        """Парсит переменную"""
        start = self.pos
        while self.pos < len(self.expression) and (self.expression[self.pos].isalnum() or self.expression[self.pos] == '_'):
            self.pos += 1
        
        var_name = self.expression[start:self.pos]
        if var_name not in self.variables:
            raise InvalidExpressionError(f"Переменная '{var_name}' не определена")
        
        return self.variables[var_name]
    
    def normalize_expression(self) -> str:
        """Возвращает нормализованное представление выражения с подставленными значениями"""
        normalized = self.expression
        # Заменяем переменные на их значения
        for var_name, value in sorted(self.variables.items(), key=lambda x: -len(x[0])):
            # Используем регулярное выражение для замены только целых переменных
            pattern = r'\b' + re.escape(var_name) + r'\b'
            normalized = re.sub(pattern, str(value), normalized)
        return normalized


class Calculator:
    """Класс калькулятора для выполнения операций"""
    
    @staticmethod
    def add(a: float, b: float) -> float:
        """Сложение"""
        return a + b
    
    @staticmethod
    def subtract(a: float, b: float) -> float:
        """Вычитание"""
        return a - b
    
    @staticmethod
    def multiply(a: float, b: float) -> float:
        """Умножение"""
        return a * b
    
    @staticmethod
    def divide(a: float, b: float) -> float:
        """Деление"""
        if b == 0:
            raise DivisionByZeroError("Деление на ноль")
        return a / b
    
    @staticmethod
    def operation(a: float, op: str, b: float) -> float:
        """Выполняет операцию над двумя операндами"""
        operations = {
            '+': Calculator.add,
            '-': Calculator.subtract,
            '*': Calculator.multiply,
            '/': Calculator.divide
        }
        
        if op not in operations:
            raise InvalidExpressionError(f"Неизвестная операция: '{op}'")
        
        return operations[op](a, b)
    
    @staticmethod
    def parse_expression(expression: str, variables: Dict[str, float]) -> float:
        """Парсит и вычисляет строковое выражение"""
        parser = ExpressionParser(expression, variables)
        return parser.parse()
    
    @staticmethod
    def view_expression(expression: str, variables: Dict[str, float]) -> str:
        """Возвращает нормализованное представление выражения"""
        parser = ExpressionParser(expression, variables)
        return parser.normalize_expression()
    
    @staticmethod
    def execute_expression(expression: str, variables: Dict[str, float]) -> float:
        """Выполняет выражение и возвращает результат"""
        return Calculator.parse_expression(expression, variables)

