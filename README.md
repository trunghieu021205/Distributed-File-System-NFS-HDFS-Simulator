# Distributed File System: NFS and HDFS Simulator

## Thông tin sinh viên

- Họ và tên: Nguyễn Trung Hiếu
- MSSV: N23DCCN088

## Mục tiêu

Mô phỏng NFS metadata lookup bằng file handle opaque, cache thuộc tính với TTL và close-to-open invalidation. Mô phỏng HDFS chia chunk, lưu hai bản sao trên DataNode và đọc khôi phục khi một node lỗi.

## Công nghệ

- Python 3.10 trở lên
- Thư viện chuẩn Python

## Cài đặt

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Chạy

```powershell
python dfs_lab.py
```

## Kiểm thử

```powershell
python -m pytest -q
```
