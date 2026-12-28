"""Maré — desktop neuroevolution lab."""
import argparse
import csv
from functools import cache
from math import cos, sin, tau
from random import Random

import pygame as pg

from ocean import Ocean, WIDTH, HEIGHT, SIZE, DURATION

BG, PANEL, EDGE = "#08131e", "#102231", "#233b49"
WHITE, GRAY, MINT, RED, GOLD = "#e9f7fa", "#99b5c6", "#52efce", "#ff796f", "#ffcf73"
AREA = pg.Rect(30, 106, WIDTH, HEIGHT)
SPEEDS = (1, 2, 4, 8)
BUTTONS = {
    "pause": (30, 661, 135, 48), "speed": (177, 661, 120, 48),
    "reset": (309, 661, 143, 48), "save": (464, 661, 170, 48),
    "minus": (1054, 252, 40, 38), "plus": (1104, 252, 40, 38)
}
KEYS = {pg.K_SPACE:"pause", pg.K_v:"speed", pg.K_r:"reset",
        pg.K_e:"save", pg.K_UP:"plus", pg.K_DOWN:"minus"}


@cache
def font(size, bold):
    return pg.font.SysFont("segoeui,dejavusans,arial", size, bold)


def label(surface, message, x, y, size=16, color=WHITE, bold=False, center=False):
    img = font(size, bold).render(str(message), True, color)
    surface.blit(img, img.get_rect(center=(x,y)) if center else (x,y))


def water():
    rng = Random(92)
    surf = pg.Surface(AREA.size)
    surf.fill("#082537")
    for i in range(180, 0, -1):
        pg.draw.ellipse(surf, (8, 38+(180-i)//8, 56+(180-i)//10),
                        (250-i*4, 165-i*2, i*8, i*4))
    for x in range(15, WIDTH, 40):
        for y in range(15, HEIGHT, 40):
            pg.draw.circle(surf, "#27505b", (x,y), 1)
    for _ in range(550):
        pg.draw.circle(surf, rng.choice(["#205061", "#1b3e4f"]),
                       (rng.randrange(WIDTH), rng.randrange(HEIGHT)), 1)
    # Bathymetric contours around submerged reefs.
    for x,y in [(0,50), (790,490), (550,-80), (190,585)]:
        for r in range(35, 188, 13):
            points = []
            for i in range(100):
                a = i*tau/100
                d = r*(1+0.1*sin(4*a+r/90)+0.05*cos(7*a))
                points.append((x+d*cos(a), y+d*sin(a)*0.73))
            pg.draw.lines(surf, "#174454", True, points)
    return surf


def swimmer(surf, x, y, angle, big, tick):
    c, s = cos(angle), sin(angle)
    scale = 1.65 if big else 1
    def p(a,b):
        return (x+scale*(a*c-b*s), y+scale*(a*s+b*c))
    color, shade = (RED, "#bd5364") if big else (MINT, "#199c9d")
    wave = 2*sin(tick*0.45+x/18)
    pg.draw.polygon(surf, shade, [p(-5,0), p(-13,-4+wave), p(-11,wave), p(-13,4+wave)])
    pg.draw.polygon(surf, shade, [p(3,0), p(-4,-7), p(-2,0), p(-4,7)])
    pg.draw.polygon(surf, color, [p(10,0), p(4,-4), p(-2,-3), p(-8,0), p(-2,3), p(4,4)])
    pg.draw.circle(surf, BG, p(5,0), 2 if big else 1)


class Lab:
    def __init__(self, seed):
        self.model = Ocean(seed)
        self.paused = False
        self.speed = 0
        self.background = water()
        self.notice = ""
        self.until = 0

    def action(self, name):
        if name == "pause":
            self.paused = not self.paused
        elif name == "speed":
            self.speed = (self.speed+1) % len(SPEEDS)
        elif name == "reset":
            self.model = Ocean(self.model.seed)
            self.notice = ""
        elif name in ("minus","plus"):
            self.model.adjust(1 if name == "plus" else -1)
        elif name == "save":
            try:
                with open("historico.csv", "w", newline="", encoding="utf-8") as out:
                    writer = csv.writer(out)
                    writer.writerow(["geracao","media","melhor","vivos","predadores_inicio","predadores_fim"])
                    writer.writerows(self.model.history)
                self.notice = "historico.csv salvo"
            except OSError:
                self.notice = "Erro ao gravar CSV"
            self.until = pg.time.get_ticks()+2500

    def render(self, screen):
        m = self.model
        screen.fill(BG)
        for i in range(3):
            pg.draw.lines(screen, MINT, False, [(32+j, 39+i*9+4*sin(j/7)) for j in range(45)], 3)
        label(screen,"MARÉ",92,23,36,WHITE,True)
        label(screen,"Laboratório de neuroevolução",218,39,18,GRAY)
        for x,color,name in [(745,MINT,"Peixes"),(862,RED,"Predadores"),(1023,GOLD,"Nutrientes")]:
            pg.draw.circle(screen,color,(x,53),5)
            label(screen,name,x+14,41,17)
        sea = self.background.copy()
        for point in m.food:
            for r,col in [(8,"#284749"),(5,"#726040"),(3,GOLD)]:
                pg.draw.circle(sea,col,point,r)
        for f in m.school:
            if f.alive:
                swimmer(sea,f.x,f.y,f.angle,False,m.tick)
        for shark in m.sharks:
            swimmer(sea,*shark,True,m.tick)
        screen.blit(sea, AREA)
        pg.draw.rect(screen,EDGE,AREA,2)
        pg.draw.rect(screen,PANEL,(884,106,286,530),border_radius=16)
        label(screen,"GERAÇÃO",909,127,14,MINT,True)
        label(screen,f"{len(m.history)+1:03}",906,144,43,WHITE,True)
        label(screen,f"{sum(f.alive for f in m.school)} / {SIZE} vivos",1032,166,17)
        pg.draw.rect(screen,EDGE,(909,216,235,6),border_radius=3)
        pg.draw.rect(screen,MINT,(909,216,int(235*m.tick/DURATION),6),border_radius=3)
        label(screen,f"Predadores   {m.predators}",909,258,17)
        label(screen,"Alimentos coletados",909,310,16,GRAY)
        label(screen,sum(f.meals for f in m.school),1100,306,20,WHITE,True)
        pg.draw.line(screen,EDGE,(909,352),(1144,352))
        label(screen,"Pontuação por geração",909,372,19,WHITE,True)
        data = m.history[-50:]
        for y in range(444,565,40):
            pg.draw.line(screen,EDGE,(909,y),(1144,y))
        if data:
            peak = max(1,max(row[2] for row in data))
            for idx,color in [(2,GOLD),(1,MINT)]:
                pts = [(910+i*232/max(1,len(data)-1),564-row[idx]*120/peak)
                       for i,row in enumerate(data)]
                if len(pts)>1:
                    pg.draw.lines(screen,color,False,pts,2)
                pg.draw.circle(screen,color,pts[-1],4)
        else:
            label(screen,"Aguardando a 1ª geração",1027,503,15,GRAY,center=True)
        for idx,x,color,title in [(1,909,MINT,"Média"),(2,1026,GOLD,"Melhor")]:
            value = f"{data[-1][idx]:.1f}" if data else "—"
            label(screen,f"{title}  {value}",x,586,15,color,True)
        names = {"pause":"Retomar" if self.paused else "Pausar", "speed":f"{SPEEDS[self.speed]}×   [V]",
                 "reset":"Reiniciar  [R]", "save":"Exportar CSV  [E]", "minus":"−", "plus":"+"}
        for key,rect in BUTTONS.items():
            hot = pg.Rect(rect).collidepoint(pg.mouse.get_pos())
            primary = key == "pause"
            pg.draw.rect(screen,("#a3ffed" if hot else MINT) if primary else (EDGE if hot else PANEL),
                         rect,border_radius=9)
            label(screen,names[key],*pg.Rect(rect).center,17,BG if primary else WHITE,True,True)
        hint = self.notice if pg.time.get_ticks()<self.until else "Clique na água para adicionar alimento"
        label(screen,hint,890,684,17,GRAY,center=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    pg.display.init()
    pg.font.init()
    pg.display.set_caption("Maré | Neuroevolução")
    screen = pg.display.set_mode((1200,740))
    lab = Lab(args.seed)
    if args.preview:
        while len(lab.model.history)<12 or lab.model.tick<120:
            lab.model.step()
        lab.render(screen)
        pg.image.save(screen,"preview.png")
        return
    clock = pg.time.Clock()
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                return
            if event.type == pg.KEYDOWN:
                lab.action(KEYS.get(event.key))
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                for key,rect in BUTTONS.items():
                    if pg.Rect(rect).collidepoint(event.pos):
                        lab.action(key)
                if AREA.collidepoint(event.pos) and len(lab.model.food)<150:
                    lab.model.food.append((event.pos[0]-AREA.x,event.pos[1]-AREA.y))
        if not lab.paused:
            for _ in range(SPEEDS[lab.speed]):
                lab.model.step()
        lab.render(screen)
        pg.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()

