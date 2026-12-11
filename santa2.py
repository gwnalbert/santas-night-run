import math
import random
import pygame

W, H = 960, 560
FPS = 60
QUOTA = 6
GROUND_Y = H - 36

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Santa's Night Run • Rooftop Delivery")
clock = pygame.time.Clock()

f_xs = pygame.font.SysFont("consolas", 13, bold=True)
f_sm = pygame.font.SysFont("consolas", 16, bold=True)
f_md = pygame.font.SysFont("consolas", 22, bold=True)
f_lg = pygame.font.SysFont("consolas", 36, bold=True)


def make_town(town):
    houses = []
    x = 180
    for i in range(QUOTA + 3):
        w = random.randint(96, 130)
        h = random.randint(135, 225)
        roof_y = GROUND_Y - h
        ch_w = 24
        ch_x = x + random.randint(24, w - 48)
        ch_y = roof_y - 34
        palette = [
            ((52, 68, 108), (112, 46, 56)),
            ((68, 56, 98), (124, 58, 48)),
            ((46, 78, 92), (96, 52, 64)),
        ][i % 3]
        houses.append({
            "x": x,
            "w": w,
            "h": h,
            "roof_y": roof_y,
            "ch_x": ch_x,
            "ch_y": ch_y,
            "ch_w": ch_w,
            "wall": palette[0],
            "roof": palette[1],
            "delivered": False,
            "cookie": random.random() < 0.65,
            "lit": [[random.random() < 0.65 for _ in range(3)] for _ in range(3)],
        })
        x += w + random.randint(52, 88)
    return houses, 220 + (town - 1) * 18


def reset_game():
    houses, speed = make_town(1)
    return {
        "town": 1,
        "score": 0,
        "combo": 0,
        "best_combo": 0,
        "delivered": 0,
        "total_delivered": 0,
        "cheer": 0.0,
        "spirit": 0.0,
        "town_clear": 0.0,
        "santa_x": 150.0,
        "santa_y": 145.0,
        "cam_x": 0.0,
        "speed": speed,
        "drop_cd": 0.0,
        "houses": houses,
        "gifts": [],
        "particles": [],
        "rings": [],
        "floats": [],
        "banner": ("", "", 0.0),
        "stars": [
            (random.randint(0, W), random.randint(18, 260), random.randint(1, 2), random.uniform(0, math.tau))
            for _ in range(70)
        ],
        "snow": [
            [random.uniform(0, W), random.uniform(0, H), random.uniform(28, 65), random.uniform(1.5, 3.2)]
            for _ in range(75)
        ],
    }


def add_burst(state, x, y, color, count=14):
    for _ in range(count):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(45, 185)
        state["particles"].append({
            "kind": "burst",
            "x": x,
            "y": y,
            "vx": math.cos(ang) * spd,
            "vy": math.sin(ang) * spd - 35,
            "life": random.uniform(0.32, 0.72),
            "max_life": 0.72,
            "color": color,
            "size": random.randint(2, 4),
            "grav": 260.0,
        })


def add_confetti(state, x, y, color, count=16):
    palette = [color, (255, 110, 122), (125, 249, 255), (120, 235, 165), (255, 255, 255)]
    for _ in range(count):
        ang = random.uniform(-math.pi, 0.2)
        spd = random.uniform(70, 220)
        state["particles"].append({
            "kind": "confetti",
            "x": x,
            "y": y,
            "vx": math.cos(ang) * spd,
            "vy": math.sin(ang) * spd - 45,
            "life": random.uniform(0.55, 1.05),
            "max_life": 1.05,
            "color": random.choice(palette),
            "size": random.randint(4, 6),
            "grav": 320.0,
        })


def add_ring(state, x, y, color, start_r=14.0, width=6.0):
    state["rings"].append({
        "x": x,
        "y": y,
        "r": start_r,
        "width": width,
        "color": color,
        "life": 0.42,
        "max_life": 0.42,
    })


def add_float(state, x, y, text, color, scale=1.0):
    state["floats"].append({
        "x": x,
        "y": y,
        "text": text,
        "color": color,
        "life": 1.0,
        "scale": scale,
    })


def set_banner(state, title, subtitle, duration):
    state["banner"] = (title, subtitle, duration)


def deliver(state, house):
    house["delivered"] = True
    state["delivered"] += 1
    state["total_delivered"] += 1
    state["combo"] += 1
    state["best_combo"] = max(state["best_combo"], state["combo"])

    mult = 2 if state["spirit"] > 0 else 1
    gain = round((100 + 25 * min(state["combo"], 8)) * mult)
    state["score"] += gain

    cx = house["ch_x"] + house["ch_w"] / 2
    cy = house["ch_y"]

    add_confetti(state, cx, cy, (255, 224, 102), 16)
    add_ring(state, cx, cy, (255, 240, 166), 14.0, 6.0)
    for _ in range(10):
        state["particles"].append({
            "kind": "spark",
            "x": cx + random.uniform(-16, 16),
            "y": cy + random.uniform(-10, 6),
            "vx": random.uniform(-40, 40),
            "vy": random.uniform(-170, -70),
            "life": 0.5,
            "max_life": 0.5,
            "color": (255, 209, 102),
            "size": 3,
            "grav": 40.0,
        })
    add_float(state, cx, cy - 16, f"+{gain}", (255, 232, 120), 1.0)

    if state["delivered"] == QUOTA:
        set_banner(state, "QUOTA MET", "KEEP GOING FOR BONUS POINTS", 1.8)

    if house["cookie"]:
        house["cookie"] = False
        state["cheer"] = min(100.0, state["cheer"] + 35.0)
        add_float(state, cx, cy - 42, "+COOKIE", (125, 249, 255), 1.0)
        if state["cheer"] >= 100.0:
            state["cheer"] = 0.0
            state["spirit"] = 8.0
            set_banner(state, "CHRISTMAS SPIRIT", "DOUBLE POINTS FOR 8 SECONDS", 2.4)


def miss(state, x, y):
    state["combo"] = 0
    add_burst(state, x, y, (255, 122, 134), 9)
    add_float(state, x, y - 14, "MISSED", (255, 122, 134), 1.0)


def drop_gift(state):
    if state["drop_cd"] > 0 or state["town_clear"] > 0:
        return
    state["drop_cd"] = 0.24
    color = random.choice([(235, 72, 88), (68, 198, 132), (245, 190, 66)])
    state["gifts"].append({
        "x": state["santa_x"] + 8,
        "y": state["santa_y"] + 16,
        "vx": state["speed"] * 0.35,
        "vy": 20.0,
        "color": color,
        "trail": [],
    })


def draw_sky_and_backdrop(surf, state, t):
    for y in range(H):
        ratio = y / H
        r = int(12 + 16 * ratio)
        g = int(18 + 26 * ratio)
        b = int(42 + 44 * ratio)
        pygame.draw.line(surf, (r, g, b), (0, y), (W, y))

    for sx, sy, sr, phase in state["stars"]:
        twinkle = 165 + int(90 * (0.5 + 0.5 * math.sin(t * 2.4 + phase)))
        pygame.draw.circle(surf, (twinkle, twinkle, min(255, twinkle + 25)), (sx, sy), sr)

    moon_x, moon_y = W - 128, 92
    glow = pygame.Surface((180, 180), pygame.SRCALPHA)
    pygame.draw.circle(glow, (255, 244, 196, 26), (90, 90), 78)
    pygame.draw.circle(glow, (255, 244, 196, 52), (90, 90), 54)
    surf.blit(glow, (moon_x - 90, moon_y - 90))
    pygame.draw.circle(surf, (252, 242, 200), (moon_x, moon_y), 34)

    parallax = state["cam_x"] * 0.18
    for i in range(-1, 9):
        hx = int(i * 170 - (parallax % 170))
        pygame.draw.ellipse(surf, (20, 30, 62), (hx - 40, GROUND_Y - 82, 250, 140))


def draw_houses(surf, state, t):
    cam_x = state["cam_x"]
    next_target = next((h for h in state["houses"] if not h["delivered"]), None)

    for h in state["houses"]:
        hx = int(h["x"] - cam_x)
        if hx + h["w"] < -80 or hx > W + 80:
            continue

        pygame.draw.rect(surf, h["wall"], (hx, h["roof_y"], h["w"], h["h"]))
        roof_pts = [
            (hx - 6, h["roof_y"] + 2),
            (hx + h["w"] // 2, h["roof_y"] - 22),
            (hx + h["w"] + 6, h["roof_y"] + 2),
        ]
        pygame.draw.polygon(surf, h["roof"], roof_pts)
        pygame.draw.line(surf, (238, 246, 255), (hx - 6, h["roof_y"] + 2), (hx + h["w"] // 2, h["roof_y"] - 22), 4)
        pygame.draw.line(surf, (238, 246, 255), (hx + h["w"] // 2, h["roof_y"] - 22), (hx + h["w"] + 6, h["roof_y"] + 2), 4)

        cols = 3
        pad_x = 14
        step_x = max(24, (h["w"] - pad_x * 2) // cols)
        for row in range(3):
            wy = h["roof_y"] + 20 + row * 34
            if wy + 18 > GROUND_Y - 8:
                continue
            for col in range(cols):
                wx = hx + pad_x + col * step_x
                win_col = (255, 222, 132) if h["lit"][row][col] else (32, 42, 68)
                pygame.draw.rect(surf, win_col, (wx, wy, 15, 18), border_radius=2)

        ch_x = int(h["ch_x"] - cam_x)
        ch_y = int(h["ch_y"])
        pygame.draw.rect(surf, (132, 54, 62), (ch_x, ch_y, h["ch_w"], 36))
        pygame.draw.rect(surf, (242, 247, 255), (ch_x - 3, ch_y - 3, h["ch_w"] + 6, 7), border_radius=2)

        cx = ch_x + h["ch_w"] // 2
        if h is next_target:
            pulse = int(4 * math.sin(t * 7))
            arrow_y = ch_y - 26 + pulse
            pygame.draw.polygon(
                surf,
                (255, 226, 108),
                [(cx - 7, arrow_y - 7), (cx + 7, arrow_y - 7), (cx, arrow_y + 2)],
            )

        if h["cookie"] and not h["delivered"]:
            cy = ch_y - 14 + int(3 * math.sin(t * 5 + h["x"] * 0.02))
            pygame.draw.circle(surf, (214, 154, 86), (cx, cy), 7)
            pygame.draw.circle(surf, (92, 54, 34), (cx - 2, cy - 2), 1)
            pygame.draw.circle(surf, (92, 54, 34), (cx + 2, cy + 1), 1)
            pygame.draw.circle(surf, (92, 54, 34), (cx - 1, cy + 3), 1)

        if h["delivered"]:
            pygame.draw.circle(surf, (108, 232, 154), (cx, ch_y - 12), 6)

    pygame.draw.rect(surf, (226, 238, 252), (0, GROUND_Y, W, H - GROUND_Y))
    pygame.draw.rect(surf, (176, 198, 228), (0, GROUND_Y + 8, W, H - GROUND_Y - 8))

def spawn_sleigh_trail(state):
    sx = state["santa_x"] - 22
    sy = state["santa_y"] + 12 + random.uniform(-3, 3)
    warm = state["spirit"] > 0
    state["particles"].append({
        "kind": "smoke",
        "x": sx,
        "y": sy,
        "vx": -random.uniform(35, 75),
        "vy": random.uniform(-14, 10),
        "life": random.uniform(0.38, 0.65),
        "max_life": 0.65,
        "color": (255, 228, 148) if warm else (218, 232, 255),
        "size": random.uniform(4.5, 7.5),
        "grav": -12.0,
    })


def draw_sleigh(surf, sx, sy, t, spirit_active):
    bob = math.sin(t * 6) * 3
    y = sy + bob

    if spirit_active:
        aura = pygame.Surface((160, 90), pygame.SRCALPHA)
        pygame.draw.ellipse(aura, (255, 224, 102, 58), (0, 0, 160, 90))
        surf.blit(aura, (sx - 36, y - 48))

    for i, rx in enumerate((58, 86)):
        stride = t * 14 + i * 1.4
        body_x = sx + rx + 11
        body_y = y + math.sin(stride) * 1.5

        for hip_dx, phase in ((-6, 0.0), (-2, 0.8), (5, math.pi), (9, math.pi + 0.8)):
            swing = math.sin(stride + phase) * 7
            lift = max(0.0, -math.cos(stride + phase)) * 4
            hip = (body_x + hip_dx, body_y + 4)
            knee = (body_x + hip_dx + swing * 0.55, body_y + 10 - lift * 0.6)
            hoof = (body_x + hip_dx + swing, body_y + 16 - lift)
            pygame.draw.line(surf, (124, 78, 48), hip, knee, 2)
            pygame.draw.line(surf, (98, 60, 36), knee, hoof, 2)

        pygame.draw.ellipse(surf, (152, 98, 62), (sx + rx, body_y - 6, 22, 13))

        head_x = sx + rx + 18
        head_y = body_y - 8
        pygame.draw.circle(surf, (168, 112, 72), (head_x, head_y), 6)

        antler_col = (214, 184, 138)
        base_x, base_y = head_x - 1, head_y - 5
        tip_x, tip_y = base_x - 5, base_y - 10
        pygame.draw.line(surf, antler_col, (base_x, base_y), (tip_x, tip_y), 2)
        pygame.draw.line(surf, antler_col, (base_x - 2, base_y - 4), (base_x + 3, base_y - 8), 2)
        pygame.draw.line(surf, antler_col, (base_x - 4, base_y - 7), (base_x - 9, base_y - 9), 2)

        if i == 1:
            pygame.draw.circle(surf, (255, 65, 75), (sx + rx + 24, head_y), 3)
        pygame.draw.line(surf, (235, 210, 150), (sx + 26, y + 2), (sx + rx + 14, body_y - 4), 2)

    pygame.draw.arc(surf, (240, 196, 84), (sx - 24, y + 6, 60, 16), math.pi, math.tau, 3)
    pygame.draw.rect(surf, (192, 42, 56), (sx - 20, y - 6, 48, 16), border_radius=5)
    pygame.draw.circle(surf, (220, 44, 58), (sx + 2, y - 12), 10)
    pygame.draw.circle(surf, (255, 224, 198), (sx + 5, y - 22), 6)
    pygame.draw.polygon(surf, (220, 44, 58), [(sx - 2, y - 26), (sx + 11, y - 26), (sx - 6, y - 35)])
    pygame.draw.circle(surf, (255, 255, 255), (sx - 7, y - 35), 3)


def draw_gifts_and_fx(surf, state):
    cam_x = state["cam_x"]

    for g in state["gifts"]:
        for idx, (tx, ty) in enumerate(g["trail"]):
            alpha = int(120 * (idx + 1) / max(1, len(g["trail"])))
            dot = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(dot, (255, 240, 180, alpha), (5, 5), 3)
            surf.blit(dot, (int(tx - cam_x) - 5, int(ty) - 5))

        gx = int(g["x"] - cam_x)
        gy = int(g["y"])
        pygame.draw.rect(surf, g["color"], (gx - 8, gy - 8, 16, 16), border_radius=3)
        pygame.draw.rect(surf, (255, 238, 150), (gx - 2, gy - 8, 4, 16))
        pygame.draw.rect(surf, (255, 238, 150), (gx - 8, gy - 2, 16, 4))

    for ring in state["rings"]:
        rx = int(ring["x"] - cam_x)
        ry = int(ring["y"])
        alpha = max(0, int(255 * (ring["life"] / ring["max_life"])))
        radius = max(1, int(ring["r"]))
        layer = pygame.Surface((radius * 2 + 16, radius * 2 + 16), pygame.SRCALPHA)
        pygame.draw.circle(
            layer,
            (*ring["color"], alpha),
            (radius + 8, radius + 8),
            radius,
            max(1, int(ring["width"])),
        )
        surf.blit(layer, (rx - radius - 8, ry - radius - 8))

    for p in state["particles"]:
        px = int(p["x"] - cam_x)
        py = int(p["y"])
        if p["kind"] == "smoke":
            ratio = max(0.0, p["life"] / p["max_life"])
            rad = max(2, int(p["size"] * (1.9 - ratio * 0.9)))
            alpha = int(135 * ratio)
            puff = pygame.Surface((rad * 2 + 4, rad * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(puff, (*p["color"], alpha), (rad + 2, rad + 2), rad)
            surf.blit(puff, (px - rad - 2, py - rad - 2))
        elif p["kind"] == "confetti":
            pygame.draw.rect(surf, p["color"], (px, py, p["size"], max(2, p["size"] - 2)))
        else:
            pygame.draw.circle(surf, p["color"], (px, py), p["size"])


    for fl in state["floats"]:
        fx = int(fl["x"] - cam_x)
        fy = int(fl["y"])
        txt = f_sm.render(fl["text"], True, fl["color"])
        surf.blit(txt, txt.get_rect(center=(fx, fy)))


def draw_hud(surf, state):
    top = pygame.Surface((W, 38), pygame.SRCALPHA)
    pygame.draw.rect(top, (10, 16, 34, 185), (0, 0, W, 38))
    surf.blit(top, (0, 0))
    surf.blit(f_sm.render("Santa's Night Run", True, (245, 248, 255)), (16, 10))
    hint = f_xs.render("SPACE / CLICK DROP  •  W/S ALTITUDE  •  R RESTART", True, (182, 200, 232))
    surf.blit(hint, (W - hint.get_width() - 16, 12))

    if state["banner"][2] > 0:
        title, sub, _ = state["banner"]
        t_surf = f_lg.render(title, True, (255, 232, 122))
        s_surf = f_xs.render(sub, True, (226, 238, 255))
        surf.blit(t_surf, t_surf.get_rect(center=(W // 2, 118)))
        surf.blit(s_surf, s_surf.get_rect(center=(W // 2, 152)))

    hud_w, hud_h = 620, 44
    hud_x = (W - hud_w) // 2
    hud_y = H - hud_h - 10
    panel = pygame.Surface((hud_w, hud_h), pygame.SRCALPHA)
    pygame.draw.rect(panel, (12, 18, 38, 215), (0, 0, hud_w, hud_h), border_radius=12)
    pygame.draw.rect(panel, (112, 146, 205, 110), (0, 0, hud_w, hud_h), 1, border_radius=12)
    surf.blit(panel, (hud_x, hud_y))

    items = [
        ("TOWN", str(state["town"]), (240, 245, 255)),
        ("DELIVERED", f"{state['delivered']}/{QUOTA}", (124, 242, 168) if state["delivered"] >= QUOTA else (240, 245, 255)),
        ("SCORE", str(state["score"]), (255, 224, 102)),
        ("COMBO", f"x{state['combo']}", (125, 249, 255)),
    ]
    for i, (label, val, col) in enumerate(items):
        ix = hud_x + 18 + i * 116
        surf.blit(f_xs.render(label, True, (158, 178, 214)), (ix, hud_y + 5))
        surf.blit(f_sm.render(val, True, col), (ix, hud_y + 20))

    bar_x = hud_x + 486
    bar_y = hud_y + 23
    bar_w, bar_h = 116, 10
    bar_label = "2X SPIRIT" if state["spirit"] > 0 else "SPIRIT"
    surf.blit(
        f_xs.render(bar_label, True, (255, 224, 102) if state["spirit"] > 0 else (158, 178, 214)),
        (bar_x, hud_y + 5),
    )
    pygame.draw.rect(surf, (36, 48, 82), (bar_x, bar_y, bar_w, bar_h), border_radius=5)
    fill_ratio = (state["spirit"] / 8.0) if state["spirit"] > 0 else (state["cheer"] / 100.0)
    fill_col = (255, 214, 92) if state["spirit"] > 0 else (112, 238, 255)
    pygame.draw.rect(surf, fill_col, (bar_x, bar_y, int(bar_w * max(0.0, min(1.0, fill_ratio))), bar_h), border_radius=5)


state = reset_game()
elapsed = 0.0
running = True

while running:
    dt = min(clock.tick(FPS) / 1000.0, 0.05)
    elapsed += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                drop_gift(state)
            elif event.key == pygame.K_r:
                state = reset_game()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            drop_gift(state)

    keys = pygame.key.get_pressed()
    move_y = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
    state["santa_y"] = max(78.0, min(230.0, state["santa_y"] + move_y * 190 * dt))

    state["drop_cd"] = max(0.0, state["drop_cd"] - dt)
    if state["spirit"] > 0:
        state["spirit"] = max(0.0, state["spirit"] - dt)
    if state["banner"][2] > 0:
        state["banner"] = (state["banner"][0], state["banner"][1], max(0.0, state["banner"][2] - dt))

    for flake in state["snow"]:
        flake[0] = (flake[0] - 25 * dt) % W
        flake[1] = (flake[1] + flake[2] * dt) % H

    if state["town_clear"] > 0:
        state["town_clear"] -= dt
        if state["town_clear"] <= 0:
            state["town"] += 1
            state["delivered"] = 0
            state["gifts"].clear()
            state["houses"], state["speed"] = make_town(state["town"])
            state["santa_x"] = 150.0
            state["cam_x"] = 0.0
    else:
        state["santa_x"] += state["speed"] * dt
        state["cam_x"] = state["santa_x"] - 170.0
        state["santa_x"] += state["speed"] * dt
        state["cam_x"] = state["santa_x"] - 170.0
        if random.random() < 42 * dt:
            spawn_sleigh_trail(state)


        last_house = state["houses"][-1]
        if state["santa_x"] > last_house["x"] + last_house["w"] + 160:
            if state["delivered"] >= QUOTA:
                bonus = 390 + state["delivered"] * 42
                state["score"] += bonus
                set_banner(state, "TOWN DELIVERED", f"TOWN BONUS +{bonus}", 2.2)
                state["town_clear"] = 2.2
            else:
                state["combo"] = 0
                state["delivered"] = 0
                state["gifts"].clear()
                state["houses"], state["speed"] = make_town(state["town"])
                state["santa_x"] = 150.0
                state["cam_x"] = 0.0
                set_banner(state, "QUOTA MISSED", "RETRYING THIS TOWN", 1.8)

    next_gifts = []
    for g in state["gifts"]:
        g["trail"].append((g["x"], g["y"]))
        if len(g["trail"]) > 6:
            g["trail"].pop(0)

        g["vy"] += 560 * dt
        g["x"] += g["vx"] * dt
        g["y"] += g["vy"] * dt

        hit = False
        for house in state["houses"]:
            if (
                not house["delivered"]
                and house["ch_x"] - 10 <= g["x"] <= house["ch_x"] + house["ch_w"] + 10
                and house["ch_y"] - 8 <= g["y"] <= house["ch_y"] + 26
            ):
                deliver(state, house)
                hit = True
                break

        if hit:
            continue

        landed = g["y"] >= GROUND_Y
        if not landed:
            for house in state["houses"]:
                if house["x"] <= g["x"] <= house["x"] + house["w"] and g["y"] >= house["roof_y"]:
                    landed = True
                    break

        if landed:
            miss(state, g["x"], g["y"])
        else:
            next_gifts.append(g)
    state["gifts"] = next_gifts

    next_particles = []
    for p in state["particles"]:
        p["life"] -= dt
        if p["life"] <= 0:
            continue
        p["vy"] += p["grav"] * dt
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        next_particles.append(p)
    state["particles"] = next_particles

    next_rings = []
    for ring in state["rings"]:
        ring["life"] -= dt
        if ring["life"] <= 0:
            continue
        ring["r"] += 115 * dt
        ring["width"] = max(1.0, ring["width"] - 10 * dt)
        next_rings.append(ring)
    state["rings"] = next_rings

    next_floats = []
    for fl in state["floats"]:
        fl["life"] -= dt
        if fl["life"] <= 0:
            continue
        fl["y"] -= 34 * dt
        next_floats.append(fl)
    state["floats"] = next_floats

    draw_sky_and_backdrop(screen, state, elapsed)
    draw_houses(screen, state, elapsed)
    draw_sleigh(screen, state["santa_x"] - state["cam_x"], state["santa_y"], elapsed, state["spirit"] > 0)
    draw_gifts_and_fx(screen, state)

    for flake in state["snow"]:
        pygame.draw.circle(screen, (238, 245, 255), (int(flake[0]), int(flake[1])), int(flake[3]))

    draw_hud(screen, state)
    pygame.display.flip()

pygame.quit()
