"""Keyboard, relative mouse and SDL gamepad input on the presentation thread."""
import math
import pygame as pg
from pygame._sdl2 import controller as pads


def stick(x,y):
    x,y=x/32768,y/32768
    r=math.hypot(x,y)
    if r<=.18:
        return 0.,0.
    scale=min(1.,(r-.18)/.82)/r
    return x*scale,y*scale


class Controls:
    def __init__(self):
        pads.init()
        self.pad=None
        self.connect()
        self.reset()

    def connect(self):
        if self.pad is not None:
            self.pad.quit()
        self.pad=next((pads.Controller(i) for i in range(pads.get_count())
                       if pads.is_controller(i)),None)

    def reset(self):
        self.held=set()
        self.rel=[0,0]
        self.triggers=set()

    def events(self,menu):
        for e in pg.event.get():
            if e.type in (pg.CONTROLLERDEVICEADDED,pg.CONTROLLERDEVICEREMOVED):
                self.connect()
                self.reset()
                if not menu and e.type==pg.CONTROLLERDEVICEREMOVED:
                    yield pg.event.Event(pg.WINDOWFOCUSLOST)
                continue
            if e.type in (pg.CONTROLLERBUTTONDOWN,pg.CONTROLLERBUTTONUP):
                button=e.button
                mapping=({pg.CONTROLLER_BUTTON_A:pg.K_RETURN,
                          pg.CONTROLLER_BUTTON_START:pg.K_RETURN,
                          pg.CONTROLLER_BUTTON_B:pg.K_ESCAPE,
                          pg.CONTROLLER_BUTTON_DPAD_UP:pg.K_UP,
                          pg.CONTROLLER_BUTTON_DPAD_DOWN:pg.K_DOWN} if menu else
                         {pg.CONTROLLER_BUTTON_START:pg.K_ESCAPE,
                          pg.CONTROLLER_BUTTON_A:pg.K_SPACE,
                          pg.CONTROLLER_BUTTON_X:pg.K_c,
                          pg.CONTROLLER_BUTTON_LEFTSTICK:pg.K_LSHIFT,
                          pg.CONTROLLER_BUTTON_LEFTSHOULDER:pg.K_LEFTBRACKET,
                          pg.CONTROLLER_BUTTON_RIGHTSHOULDER:pg.K_RIGHTBRACKET})
                if button not in mapping:continue
                e=pg.event.Event(pg.KEYDOWN if e.type==pg.CONTROLLERBUTTONDOWN else pg.KEYUP,
                                 key=mapping[button])
            if e.type==pg.CONTROLLERAXISMOTION and not menu:
                if e.axis not in (pg.CONTROLLER_AXIS_TRIGGERLEFT,pg.CONTROLLER_AXIS_TRIGGERRIGHT):
                    continue
                key=pg.K_e if e.axis==pg.CONTROLLER_AXIS_TRIGGERRIGHT else pg.K_f
                down=e.value>10000
                if down==(key in self.triggers):continue
                if down:self.triggers.add(key)
                else:self.triggers.discard(key)
                e=pg.event.Event(pg.KEYDOWN if down else pg.KEYUP,key=key)
            if e.type==pg.KEYDOWN:self.held.add(e.key)
            if e.type==pg.KEYUP:self.held.discard(e.key)
            if not menu and e.type==pg.MOUSEMOTION:
                self.rel[0]+=e.rel[0]
                self.rel[1]+=e.rel[1]
            yield e

    def sample(self,view,elapsed):
        held=self.held
        dx,dy=self.rel
        self.rel=[0,0]
        x,y,rx,ry=0.,0.,0.,0.
        if self.pad and self.pad.attached():
            axis=self.pad.get_axis
            x,y=stick(axis(pg.CONTROLLER_AXIS_LEFTX),axis(pg.CONTROLLER_AXIS_LEFTY))
            rx,ry=stick(axis(pg.CONTROLLER_AXIS_RIGHTX),axis(pg.CONTROLLER_AXIS_RIGHTY))
        rate=min(.1,elapsed)*2.6
        view.yaw-=dx*.0026+rate*(rx+(pg.K_RIGHT in held)-(pg.K_LEFT in held))
        view.pitch=max(-1.5,min(1.5,view.pitch-dy*.0026-rate*(ry+(pg.K_DOWN in held)-(pg.K_UP in held))))
        return ((pg.K_w in held)-(pg.K_s in held)-y,
                (pg.K_d in held)-(pg.K_a in held)+x,
                bool({pg.K_LSHIFT,pg.K_RSHIFT} & held))


class Feedback:
    """Play short native PCM cues when the audio device is available."""
    def __init__(self, native):
        import ctypes as c
        self.cues=[]
        try:
            pg.mixer.init(24000,-16,1,512,allowedchanges=0)
        except pg.error:
            return
        fill=native.lib.tide_contact_sound
        fill.argtypes=(c.c_uint32,c.POINTER(c.c_int16),c.c_size_t)
        fill.restype=c.c_uint32
        for kind in range(4):
            samples=(c.c_int16*2880)()
            if fill(kind,samples,len(samples))!=1:
                raise RuntimeError("Contact cue failed")
            self.cues.append(pg.mixer.Sound(buffer=bytes(samples)))

    def play(self,kind):
        if self.cues:self.cues[kind].play()
