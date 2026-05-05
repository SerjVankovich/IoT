#!/bin/bash

# Water Flow Monitoring System - Startup Script

echo "Система мониторинга потока воды"
echo "=================================="
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker не установлен${NC}"
    echo "Установите Docker с https://www.docker.com"
    exit 1
fi

echo -e "${GREEN}Docker найден${NC}"

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Docker Compose не установлен${NC}"
    exit 1
fi

echo -e "${GREEN}Docker Compose найден${NC}"
echo ""

# Check if Docker daemon is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Docker демон не запущен${NC}"
    echo "Пожалуйста, запустите Docker Desktop"
    exit 1
fi

echo -e "${GREEN}Docker демон активен${NC}"
echo ""

# Menu
echo "Выберите опцию:"
echo "1. Запустить всю систему (Docker Compose)"
echo "2. Запустить только API"
echo "3. Запустить только Frontend"
echo "4. Остановить систему"
echo "5. Просмотреть логи"
echo "6. Очистить данные и контейнеры"
echo ""

read -p "Введите номер (1-6): " choice

case $choice in
    1)
        echo -e "${YELLOW}Запуск всей системы...${NC}"
        docker-compose up --build
        ;;
    2)
        echo -e "${YELLOW}Запуск только API...${NC}"
        docker-compose up --build api
        ;;
    3)
        echo -e "${YELLOW}Запуск только frontend...${NC}"
        docker-compose up --build frontend
        ;;
    4)
        echo -e "${YELLOW}Остановка системы...${NC}"
        docker-compose down
        echo -e "${GREEN}Система остановлена${NC}"
        ;;
    5)
        echo -e "${YELLOW}Логи системы:${NC}"
        docker-compose logs -f
        ;;
    6)
        echo -e "${RED}Это удалит все данные и контейнеры.${NC}"
        read -p "Вы уверены? (y/n): " confirm
        if [ "$confirm" = "y" ]; then
            echo -e "${YELLOW}Очистка...${NC}"
            docker-compose down -v
            rm -rf data/
            echo -e "${GREEN}Очистка завершена${NC}"
        else
            echo "Отменено"
        fi
        ;;
    *)
        echo -e "${RED}Неверный выбор${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}Готово.${NC}"
echo ""
echo "Адреса доступа:"
echo "  Frontend: http://localhost:3000"
echo "  API:      http://localhost:5000"
echo ""
