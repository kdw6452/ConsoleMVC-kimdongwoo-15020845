from abc import ABC, abstractmethod

from models.sample import Sample


class SampleRepository(ABC):
    @abstractmethod
    def get_all(self) -> list[Sample]: ...

    @abstractmethod
    def get_by_id(self, sample_id: int) -> Sample | None: ...

    @abstractmethod
    def get_by_name(self, name: str) -> list[Sample]: ...

    @abstractmethod
    def add(self, sample: Sample) -> Sample: ...

    @abstractmethod
    def remove(self, sample_id: int) -> bool: ...


class InMemorySampleRepository(SampleRepository):
    def __init__(self) -> None:
        self._store: dict[int, Sample] = {}
        self._next_id: int = 1

    def get_all(self) -> list[Sample]:
        return list(self._store.values())

    def get_by_id(self, sample_id: int) -> Sample | None:
        return self._store.get(sample_id)

    def get_by_name(self, name: str) -> list[Sample]:
        keyword = name.lower()
        return [s for s in self._store.values() if keyword in s.name.lower()]

    def add(self, sample: Sample) -> Sample:
        sample.id = self._next_id
        self._next_id += 1
        self._store[sample.id] = sample
        return sample

    def remove(self, sample_id: int) -> bool:
        if sample_id not in self._store:
            return False
        del self._store[sample_id]
        return True
