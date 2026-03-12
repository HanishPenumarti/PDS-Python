import sys
import struct

from pds import *




class Hospital:
    def __init__(self, hospital_id=0, name="", address="", email=""):
        self.hospital_id = hospital_id
        self.name = name
        self.address = address
        self.email = email

    def to_bytes(self):
        name = self.name.encode().ljust(100, b'\0')
        address = self.address.encode().ljust(200, b'\0')
        email = self.email.encode().ljust(50, b'\0')

        return struct.pack("i", self.hospital_id) + name + address + email

    @staticmethod
    def from_bytes(data):
        hospital_id = struct.unpack("i", data[:4])[0]
        name = data[4:104].rstrip(b'\0').decode()
        address = data[104:304].rstrip(b'\0').decode()
        email = data[304:354].rstrip(b'\0').decode()

        return Hospital(hospital_id, name, address, email)


def TREPORT(a1, a2=""):
    print(f"Status: {a1} - {a2}\n")


def pds_create(repo_name):
    return create_db(repo_name)


def pds_open(repo_name, rec_size):
    return open_db(repo_name, rec_size)


def add_record(key, record):
    return store_db(key, record)


def search_record(key):
    return get_db(key)


def update_record(key, record):
    return update_db(key, record)


def delete_record(key):
    return delete_db(key)


def pds_close():
    return close_db()


def process_line(test_case):

    tokens = test_case.strip().split()

    command = tokens[0]

    print(f"Test case: {test_case}", end="")

    if command == "CREATE":

        dbname = tokens[1]
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        status = pds_create(dbname)

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"pds_create returned status {status}")

    elif command == "OPEN":

        dbname = tokens[1]
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        rec_size = 354

        status = pds_open(dbname, rec_size)

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"pds_open returned status {status}")

    elif command == "STORE":

        hospital_id = int(tokens[1])
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        name = tokens[3]
        address = tokens[4]
        email = tokens[5]

        h = Hospital(hospital_id, name, address, email)

        status = add_record(hospital_id, h.to_bytes())

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"add_record returned status {status}")

    elif command == "SEARCH":

        hospital_id = int(tokens[1])

        if tokens[2] == "0":

            expected_status = SUCCESS
            expected_name = tokens[3]
            expected_address = tokens[4]
            expected_email = tokens[5]

        else:
            expected_status = REC_NOT_FOUND

        status, data = search_record(hospital_id)

        if status != expected_status:
            TREPORT("FAIL", f"search key: {hospital_id}; Got status {status}")

        else:

            if expected_status == SUCCESS:

                h = Hospital.from_bytes(data)

                if (h.hospital_id == hospital_id and
                        h.name == expected_name and
                        h.address == expected_address and
                        h.email == expected_email):

                    TREPORT("PASS")

                else:

                    TREPORT(
                        "FAIL",
                        f"Hospital data mismatch Expected:{{{hospital_id},{expected_name},{expected_address},{expected_email}}} "
                        f"Got:{{{h.hospital_id},{h.name},{h.address},{h.email}}}"
                    )

            else:
                TREPORT("PASS")

    elif command == "UPDATE":

        hospital_id = int(tokens[1])
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        name = tokens[3]
        address = tokens[4]
        email = tokens[5]

        h = Hospital(hospital_id, name, address, email)

        status = update_record(hospital_id, h.to_bytes())

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"update_record returned status {status}")

    elif command == "DELETE":

        hospital_id = int(tokens[1])
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        status = delete_record(hospital_id)

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"delete_record returned status {status}")

    elif command == "CLOSE":

        expected_status = SUCCESS if tokens[1] == "0" else FAILURE

        status = pds_close()

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"pds_close returned status {status}")


def main():

    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} testcasefile")
        sys.exit(1)

    with open(sys.argv[1], "r") as f:

        for line in f:

            if line.strip() == "":
                continue

            process_line(line)


if __name__ == "__main__":
    main()