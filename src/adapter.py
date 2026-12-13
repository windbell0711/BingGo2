import pygame
from PIL import Image
import json
from io import BytesIO
from typing import Optional, Protocol


class Adapter(Protocol):
    def get_input(self) -> list[pygame.event.Event]:
        ...

    def output_img(self, surface: pygame.Surface):
        ...


class LocalAdapter:
    def get_input(self) -> list[pygame.event.Event]:
        _ = pygame.event.get()
        print(_)
        return _

    def output_img(self, surface: pygame.Surface):
        pygame.display.flip()


class RemoteAdapter:

    KEYMAP = {
        "ArrowUp": pygame.K_UP,
        "ArrowDown": pygame.K_DOWN,
        "ArrowLeft": pygame.K_LEFT,
        "ArrowRight": pygame.K_RIGHT,
        "Enter": pygame.K_RETURN,
        "Escape": pygame.K_ESCAPE,
        "Backspace": pygame.K_BACKSPACE,
        " ": pygame.K_SPACE,
        "a": pygame.K_a, "d": pygame.K_d, "w": pygame.K_w,
        "s": pygame.K_s, "r": pygame.K_r, "u": pygame.K_u,
    }

    def __init__(self, in_q, out_q):
        self.in_q = in_q
        self.out_q = out_q

        self._last_data = -1

    def get_input(self) -> list[pygame.event.Event]:
        events = pygame.event.get()
        while not self.in_q.empty():
            _ = self.in_q.get()
            typ = _.get("type")
            arg = _.get("arg")
            print(typ, arg)
            if typ == "keydown":
                events.append(pygame.event.Event(
                    pygame.KEYDOWN,
                    key=RemoteAdapter.KEYMAP[arg],
                    mod=pygame.KMOD_NONE,
                    # unicode=" ",
                ))
            elif typ == "mousedown":
                print(arg[0] * pygame.display.Info().current_w, arg[1] * pygame.display.Info().current_h)
                print("surface:", pygame.display.get_surface().get_size(),
                      "info:", pygame.display.Info().current_w, pygame.display.Info().current_h)
                events.append(pygame.event.Event(
                    pygame.MOUSEBUTTONDOWN,
                    pos=(int(arg[0] * pygame.display.Info().current_w), int(arg[1] * pygame.display.Info().current_h)),
                    button=1,  # 全部走左键
                ))
            elif typ == "mouseup":
                events.append(pygame.event.Event(
                    pygame.MOUSEBUTTONUP,
                    pos=(int(arg[0] * pygame.display.Info().current_w), int(arg[1] * pygame.display.Info().current_h)),
                    button=1,  # 全部走左键
                ))
            elif typ =="quit":
                events.append(pygame.event.Event(
                    pygame.QUIT
                ))
        return events

    def output_img(self, surface: pygame.Surface):

        pygame.display.flip()  # TODO: debug

        data = pygame.image.tobytes(surface, "RGB")
        if data != self._last_data:
            self._last_data = data
            self.out_q.put(RemoteAdapter._encode_jpeg(data, *surface.get_size()))

    @staticmethod
    def _encode_jpeg(rgb_bytes: bytes, w: int, h: int, quality: int = 70) -> bytes:
        img = Image.frombytes("RGB", (w, h), rgb_bytes)
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        return buf.getvalue()
