from dfs_lab import ClientCache, HDFSDataNodes, MetadataServer


def test_opaque_file_handle_and_stale_handle():
    server = MetadataServer()
    handle = server.lookup("/data/report.txt")
    assert len(handle) == 16
    assert server.read(handle)["path"] == "/data/report.txt"
    assert server.read("not-a-handle") == {"error": "stale file handle"}


def test_close_to_open_ttl_cache_expiration():
    server = MetadataServer()
    handle = server.lookup("/report")
    cache = ClientCache(ttl=5)

    first, first_status = cache.get(handle, server, now=10)
    second, second_status = cache.get(handle, server, now=12)
    third, third_status = cache.get(handle, server, now=16)

    assert first_status == "MISS/TTL"
    assert second_status == "HIT"
    assert third_status == "MISS/TTL"
    assert first["mtime"] == second["mtime"] == third["mtime"]


def test_close_forces_next_open_to_refresh():
    server = MetadataServer()
    handle = server.lookup("/report")
    cache = ClientCache(ttl=100)
    cache.get(handle, server, now=10)
    server.update(handle)
    cache.close(handle)
    refreshed, status = cache.get(handle, server, now=11)
    assert status == "MISS/TTL"
    assert refreshed["mtime"] == server.attributes(handle)["mtime"]


def test_hdfs_two_replica_chunks_recover_after_node_loss():
    cluster = HDFSDataNodes(count=3, chunk_size=2, replication_factor=2)
    assert cluster.write("report", b"abcdefgh") == 4
    cluster.nodes[0].clear()
    assert cluster.read_chunk("report", 0) == b"ab"
    assert cluster.read_chunk("report", 3) == b"gh"
