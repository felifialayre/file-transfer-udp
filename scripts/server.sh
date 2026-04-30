RESULT=""

case $3 in
    0)
        RESULT="-q"
        ;;
    1)
        RESULT="-v"
        ;;
esac

python3 src/start-server.py -H "$1" -p "$2" -s storage/ $RESULT