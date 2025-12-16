@echo off
chcp 65001 > nul 
set "API_URL=http://localhost:8000/api/send_message/"
set "USERNAME=jojo"
set "MESSAGE=Тест: Успешное уведомление для %USERNAME%."

echo Отправка текстового уведомления для пользователя: %USERNAME%
echo Запрос к: %API_URL%

curl -X POST %API_URL% ^
-H "Content-Type: application/json" ^
-d "{ \"username\": \"%USERNAME%\", \"text\": \"%MESSAGE%\" }"

echo.
pause