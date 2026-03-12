import struct
from dataclasses import dataclass, field
from pathlib import Path

SUCCESS = 0
FAILURE = -1
REC_NOT_FOUND = -2
OPEN = 1
CLOSED = 0
DELETED = 1
NOT_DELETED = 0

@dataclass
class RecNdx:
    key: int
    loc: int
    is_deleted: int
    old_key: int

@dataclass
class DBInfo:
    dbname: str = ""
    dbfile = None
    status: int = CLOSED
    rec_size: int = 0
    indexarr: list = field(default_factory=list)

cdb_info = DBInfo()


def create_db(dbname: str):
    dat = Path(dbname + ".dat")
    ndx = Path(dbname + ".ndx")

    with open(dat, "wb"):
        pass

    with open(ndx, "wb") as f:
        f.write(struct.pack("i", 0))

    return SUCCESS


def open_db(dbname: str, rec_size: int):
    dat = dbname + ".dat"
    ndx = dbname + ".ndx"

    if not Path(dat).exists() or not Path(ndx).exists():
        return FAILURE

    cdb_info.dbfile = open(dat, "rb+")
    cdb_info.dbname = dbname
    cdb_info.rec_size = rec_size
    cdb_info.status = OPEN

    with open(ndx, "rb") as f:
        rec_count = struct.unpack("i", f.read(4))[0]

        cdb_info.indexarr.clear()

        for _ in range(rec_count):
            key, loc, is_deleted, old_key = struct.unpack("=iqii", f.read(20))
            cdb_info.indexarr.append(
                RecNdx(key, loc, is_deleted, old_key)
            )

    return SUCCESS


def store_db(key: int, data: bytes):

    if cdb_info.status != OPEN:
        return FAILURE
    # SEEK_END
    cdb_info.dbfile.seek(0, 2)
    loc = cdb_info.dbfile.tell()

    cdb_info.dbfile.write(struct.pack("i", key))
    cdb_info.dbfile.write(data)

    cdb_info.indexarr.append(
        RecNdx(key, loc, NOT_DELETED, key)
    )

    return SUCCESS


def get_db(key: int):

    if cdb_info.status != OPEN:
        return FAILURE, None

    for rec in cdb_info.indexarr:
        if rec.key == key and rec.is_deleted == NOT_DELETED:

            cdb_info.dbfile.seek(rec.loc)

            _ = struct.unpack("i", cdb_info.dbfile.read(4))[0]
            data = cdb_info.dbfile.read(cdb_info.rec_size)

            return SUCCESS, data

    return REC_NOT_FOUND, None


def update_db(key: int, new_data: bytes):

    if cdb_info.status != OPEN:
        return FAILURE

    for rec in cdb_info.indexarr:
        if rec.key == key and rec.is_deleted == NOT_DELETED:

            cdb_info.dbfile.seek(rec.loc)

            cdb_info.dbfile.write(struct.pack("i", key))
            cdb_info.dbfile.write(new_data)

            return SUCCESS

    return REC_NOT_FOUND


def delete_db(key: int):

    if cdb_info.status != OPEN:
        return FAILURE

    for rec in cdb_info.indexarr:
        if rec.key == key:
            rec.key = -1
            rec.is_deleted = DELETED
            return SUCCESS

    return FAILURE


def undelete_db(key: int):

    if cdb_info.status != OPEN:
        return FAILURE

    for rec in cdb_info.indexarr:
        if rec.old_key == key and rec.key == -1:
            rec.key = key
            rec.is_deleted = NOT_DELETED
            return SUCCESS

    return REC_NOT_FOUND


def close_db():

    if cdb_info.status != OPEN:
        return FAILURE

    ndx = cdb_info.dbname + ".ndx"

    with open(ndx, "wb") as f:

        f.write(struct.pack("i", len(cdb_info.indexarr)))

        for rec in cdb_info.indexarr:
            f.write(struct.pack(
                "=iqii",
                rec.key,
                rec.loc,
                rec.is_deleted,
                rec.old_key
            ))

    cdb_info.dbfile.close()
    cdb_info.status = CLOSED

    return SUCCESS