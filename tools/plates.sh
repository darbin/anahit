#!/bin/sh
set -eu
mkdir -p qa/plates
python3 tools/study.py "study('plates/Face',[0,215,0,40],-.21,960);study('plates/Left',[0,215,0,40],1.36,960);study('plates/Right',[0,215,0,40],-1.78,960);study('plates/Oblique',[0,215,0,40],.5,960);study('plates/Front',full,0,1200);study('plates/Back',full,3.14,1200);study('plates/LeftHand',[43,119,33,38],-.64,960,.24);study('plates/RightHand',[-12,109,22,34],-.24,960);study('plates/Legs',[1,51,7,124],-.17,960,.06);study('plates/RightProfile',[-12,109,25,33],.78,960,-.18);study('plates/Above',[1,215,0,45],.09,720,.89);study('plates/Below',full,.4,880,-.65);study('plates/FaceRevision',[.019,211.84,1,42],-.108,600,-.035)"
python3 tools/aligned.py
