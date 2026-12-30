import hashlib
import time


class MetadataServer:
    def __init__(self):
        self.files = {}

    def lookup(self, path):
        normalized_path = "/" + path.strip("/")
        handle = hashlib.sha256(normalized_path.encode("utf-8")).hexdigest()[:16]
        self.files[handle] = {"path": normalized_path, "mtime": time.time()}
        return handle

    def update(self, handle):
        if handle not in self.files:
            raise KeyError("unknown file handle")
        self.files[handle]["mtime"] = time.time()
        return self.files[handle]["mtime"]

    def attributes(self, handle):
        if handle not in self.files:
            return {"error": "stale file handle"}
        return {"mtime": self.files[handle]["mtime"]}

    def read(self, handle):
        record = self.files.get(handle)
        if record is None:
            return {"error": "stale file handle"}
        return {
            "path": record["path"],
            "mtime": record["mtime"],
            "data": record["path"].encode("utf-8"),
        }


class ClientCache:
    def __init__(self, ttl=1.0):
        if ttl < 0:
            raise ValueError("TTL must be non-negative")
        self.ttl = ttl
        self._cache = {}

    def get(self, handle, metadata_server, now=None):
        now = time.time() if now is None else now
        entry = self._cache.get(handle)
        if entry and now - entry["checked_at"] < self.ttl:
            return entry["data"], "HIT"

        result = metadata_server.read(handle)
        if "error" in result:
            self._cache.pop(handle, None)
            return result, "STALE"
        self._cache[handle] = {"data": result, "mtime": result["mtime"], "checked_at": now}
        return result, "MISS/TTL"

    def close(self, handle):
        self._cache.pop(handle, None)


class HDFSDataNodes:
    def __init__(self, count=3, chunk_size=2, replication_factor=2):
        if count < replication_factor or chunk_size <= 0:
            raise ValueError("invalid DataNode or chunk configuration")
        self.nodes = {index: {} for index in range(count)}
        self.chunk_size = chunk_size
        self.replication_factor = replication_factor

    def write(self, key, data):
        chunks = [data[i:i + self.chunk_size] for i in range(0, len(data), self.chunk_size)]
        for index, chunk in enumerate(chunks):
            primary = index % len(self.nodes)
            for offset in range(self.replication_factor):
                node = (primary + offset) % len(self.nodes)
                self.nodes[node][f"{key}-{index}"] = chunk
        return len(chunks)

    def read_chunk(self, key, chunk_index):
        block_id = f"{key}-{chunk_index}"
        for node in self.nodes.values():
            if block_id in node:
                return node[block_id]
        return None


if __name__ == "__main__":
    metadata = MetadataServer()
    handle = metadata.lookup("/data/report.txt")
    cache = ClientCache(ttl=0.1)
    print("NFS file handle:", handle)
    print("NFS close-to-open cache:", cache.get(handle, metadata)[1])
    print("NFS repeated read:", cache.get(handle, metadata)[1])

    datanodes = HDFSDataNodes()
    print("HDFS chunks written:", datanodes.write("report", b"abcdefgh"))
    datanodes.nodes[0].clear()
    print("HDFS recovered chunk:", datanodes.read_chunk("report", 0))
