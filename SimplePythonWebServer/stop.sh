#! /bin/bash

# stop the server that was started with start.sh

pid=`cat ,pypid`
ps --pid $pid
echo "This is the server PID: ${pid}"
kill ${pid}
echo "${pid} should be dead"
ps --pid $pid