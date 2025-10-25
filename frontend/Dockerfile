# Используем Node 20 Alpine
FROM node:20-alpine

# Создаем рабочую директорию
WORKDIR /app

# Копируем package.json и package-lock.json
COPY package*.json ./

# Устанавливаем все зависимости (включая dev, нужны для сборки)
RUN npm install

# Копируем весь исходный код
COPY . .

# Указываем порт для dev сервера
EXPOSE 3000

# Команда запуска dev сервера
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
