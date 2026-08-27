# orchestration/state_store.py
class StateStore:
    def __init__(self):
        self._state = {}
        self._listeners = []

    def set_state(self, key, value):
        self._state[key] = value
        self._notify_listeners()

    def get_state(self):
        return self._state.copy()

    def add_listener(self, callback):
        self._listeners.append(callback)

    def remove_listener(self, callback):
        if callback in self._listeners:
            self._listeners.remove(callback)

    def _notify_listeners(self):
        for callback in self._listeners:
            callback(self._state.copy())