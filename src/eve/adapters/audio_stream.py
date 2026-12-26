from eve.domain.ports import AudioSource
from typing import AsyncIterator
import asyncio
import sounddevice as sd
from contextlib import aclosing, asynccontextmanager
import logging


logger = logging.getLogger(__name__)

class SoundDeviceAudioSource(AudioSource):
    def __init__(
            self,
            queue_max_size: int,
            sample_rate: int,
            blocksize: int,
            channels: int):
        self.queue: asyncio.Queue[bytes] | None = None
        self.stream: sd.RawInputStream | None = None
        self.loop: asyncio.AbstractEventLoop | None = None
        self.max_size: int = queue_max_size
        self.sample_rate = sample_rate
        self.blocksize = blocksize
        self.channels = channels
        self.dtype = 'int16'

    def enqueue(self, chunk: bytes):
        try:
            # в отличие от обычного put не блокирует корутину
            # и не ждет появления свободного места, а кладет сразу
            # или кидает исключение
            self.queue.put_nowait(chunk)
        except asyncio.QueueFull:
            self.dropped += 1
            if self.dropped % 50 == 0:
                logger.warning(f'Очередь переполнена, пропущено чанков: {self.dropped}')

    def callback(self, indata, frames, time_info, status):
        if status:
            logger.warning('Audio status: %s', status)

        self.loop.call_soon_threadsafe(self.enqueue, bytes(indata))

    async def iter_chunks(self) -> AsyncIterator[bytes]:
        # генератор, который будет итерирвоаться по чанкам аудио
        # его и вернем в stream 
        # выход из генератора прописан в aclosing
        while True:
            yield await self.queue.get()

    @asynccontextmanager
    async def stream(self) -> AsyncIterator[bytes]:
        self.loop = asyncio.get_running_loop()
        self.queue = asyncio.Queue(maxsize=self.max_size)
        self.stream = sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=self.blocksize,
            channels=self.channels,
            dtype=self.dtype,
            callback=self.callback
        )
        # после запуска звуки записываются в очередь в отдельном потоке
        self.stream.start()
        try:
            # aclosing - встроенная обертка для контекстного менеджера
            # нужен чтобы безопасно закрыть асинхронный генератор
            async with aclosing(self.iter_chunks()) as iter:
                yield iter
        finally:
            self.stream.stop()
            self.stream.close()
            self.stream = None
            self.queue = None

