import multiprocessing as mp

def game_process(room_id, config, in_q, out_q):
    # import os
    # os.environ["SDL_VIDEODRIVER"] = "dummy"
    from src import display, adapter
    rmtadp = adapter.RemoteAdapter(in_q, out_q)
    display.play(rmtadp)

def spawn_room(room_id, config) -> tuple[mp.Process, mp.Queue, mp.Queue]:
    in_q, out_q = mp.Queue(), mp.Queue()
    p = mp.Process(target=game_process, args=(room_id, config, in_q, out_q))
    p.start()
    return p, in_q, out_q
