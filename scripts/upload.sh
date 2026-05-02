RESULT=""

case $4 in
    0)
        RESULT="-q"
        ;;
    1)
        RESULT="-v"
        ;;
esac

python3 src/upload.py -H "$1" -p "$2" -s data/ -n "$3" -r gbn $RESULT