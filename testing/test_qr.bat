@echo off
chcp 65001 > nul 
set "API_URL=http://localhost:8000/api/send_message/"
set "USERNAME=Jojo"
set "MESSAGE=Победа! Промокод со скидкой: DGGGT!"
set "QR_DATA=DGGGT"

echo Отправка уведомления с QR-кодом для пользователя: %USERNAME%
echo QR-данные: %QR_DATA%

curl -X POST %API_URL% ^
-H "Content-Type: application/json" ^
-d "{ \"username\": \"%USERNAME%\", \"text\": \"%MESSAGE%\", \"qr_message\": \"%QR_DATA%\" }"

echo.
pause