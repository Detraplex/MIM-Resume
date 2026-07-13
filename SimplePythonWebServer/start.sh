#! /bin/bash

# usage: start.sh [-P portnum]
# start.sh
#   to start the server from configuration

nohup pageserver/pageserver.py $* &
echo $! >,pypid
pid=`cat ,pypid`
ps --pid $pid
