# NFS and HDFS simulator

The metadata service maps paths to opaque file handles and provides file attributes. The client cache uses an attribute TTL and supports close-to-open invalidation. The HDFS demonstration slices data into configurable chunks and stores each chunk on two simulated DataNodes; reads can recover a chunk after one replica is lost.

Run `python dfs_lab.py`. Install pytest using `python -m pip install -r requirements.txt` and run `python -m pytest -q`.
