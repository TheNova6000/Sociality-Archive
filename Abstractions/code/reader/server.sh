# Talk to the cloud server with the address and key named in the main project's own deploy/oracle/server.json (never printed).   . server.sh; on "<command>"; up <file>; down <file> <to>
S="/d/College/Year 2/Term 2/Sociality News Archive/deploy/oracle/server.json"; J() { /c/Users/srikr/.venvs/term2/Scripts/python.exe -I -c "import json,sys,os; print(os.path.expanduser(json.load(open(sys.argv[1]))[sys.argv[2]]).replace(chr(92),'/'),end='')" "$S" "$1"; }
KEY=$(J key); HOST=$(J host); O="-o ConnectTimeout=20 -o BatchMode=yes"
on() { ssh -i "$KEY" $O "$HOST" "$@"; }; up() { scp -q -i "$KEY" $O "$1" "$HOST:"; }; down() { scp -q -i "$KEY" $O "$HOST:$1" "$2"; }
