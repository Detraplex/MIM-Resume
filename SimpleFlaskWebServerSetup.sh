#!/bin/bash
function basic_setup() {
    mkdir templates static static/css pageserver
    touch static/css/page.css templates/page.html
    touch setup.sh README.md Makefile requierments.txt Dockerfile server.py api.ini
    ini_setup
    dockerfile_setup
}

function ini_setup() {
    echo -e "[DEFAULT]\nPORT=6006\DEBUG=True\SECRET_KEY=iamroot" > api.ini
}

function dockerfile_setup() {
    echo -e "From python:3.10-slim\n\nWORKDIR /app\nCOPY requierments.txt .\nRUN pip install requierments.txt\nCOPY . .\nENV PYTHONPATH=/app\nENV FLASK_APP=server.py\nENV FLASK_ENV=development\nEXPOSE 5005\nENTRYPOINT [\"python\", \"server.py\"]" > Dockerfile
}

function manage_menu() {
    echo "1 bare bones flask server (just files and folders nothing is in them)"
    echo "2 flask server with basic func (folders and files got stuff flask works)"
    echo "exit"
    echo "clean"

    until [[ $MENU_OPTION =~ ^[1-4]$ ]]; do
        read -rp"select and option: " MENU_OPTION
    done
    case $MENU_OPTION in
    1)
        basic_setup
        ;;
    2)
        flask_setup
        ;;
    3)
        exit 0
        ;;
    4)
        rm -r *
        ;;
    esac
}

manage_menu
