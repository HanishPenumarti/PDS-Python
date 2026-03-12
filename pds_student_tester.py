import sys
import struct

from pds import *

SUCCESS = 0
FAILURE = -1
REC_NOT_FOUND = -2


class Student:
    def __init__(self, student_id=0, name="", branch="", email=""):
        self.student_id = student_id
        self.name = name
        self.branch = branch
        self.email = email

    def to_bytes(self):
        name = self.name.encode().ljust(100, b'\0')
        branch = self.branch.encode().ljust(50, b'\0')
        email = self.email.encode().ljust(50, b'\0')

        return struct.pack("i", self.student_id) + name + branch + email

    @staticmethod
    def from_bytes(data):
        student_id = struct.unpack("i", data[:4])[0]
        name = data[4:104].rstrip(b'\0').decode()
        branch = data[104:154].rstrip(b'\0').decode()
        email = data[154:204].rstrip(b'\0').decode()

        return Student(student_id, name, branch, email)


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

    rec_size = 204  # 4 + 100 + 50 + 50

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

        status = pds_open(dbname, rec_size)

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"pds_open returned status {status}")

    elif command == "STORE":

        student_id = int(tokens[1])
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        name = tokens[3]
        branch = tokens[4]
        email = tokens[5]

        s = Student(student_id, name, branch, email)

        status = add_record(student_id, s.to_bytes())

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"add_record returned status {status}")

    elif command == "SEARCH":

        student_id = int(tokens[1])

        if tokens[2] == "0":
            expected_status = SUCCESS
            expected_name = tokens[3]
            expected_branch = tokens[4]
            expected_email = tokens[5]
        else:
            expected_status = REC_NOT_FOUND

        status, data = search_record(student_id)

        if status != expected_status:
            TREPORT("FAIL", f"search key: {student_id}; Got status {status}")

        else:

            if expected_status == SUCCESS:

                s = Student.from_bytes(data)

                if (s.student_id == student_id and
                        s.name == expected_name and
                        s.branch == expected_branch and
                        s.email == expected_email):

                    TREPORT("PASS")

                else:

                    TREPORT(
                        "FAIL",
                        f"Student data mismatch Expected:{{{student_id},{expected_name},{expected_branch},{expected_email}}} "
                        f"Got:{{{s.student_id},{s.name},{s.branch},{s.email}}}"
                    )

            else:
                TREPORT("PASS")

    elif command == "UPDATE":

        student_id = int(tokens[1])
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        name = tokens[3]
        branch = tokens[4]
        email = tokens[5]

        s = Student(student_id, name, branch, email)

        status = update_record(student_id, s.to_bytes())

        if status == expected_status:
            TREPORT("PASS")
        else:
            TREPORT("FAIL", f"update_record returned status {status}")

    elif command == "DELETE":

        student_id = int(tokens[1])
        expected_status = SUCCESS if tokens[2] == "0" else FAILURE

        status = delete_record(student_id)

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