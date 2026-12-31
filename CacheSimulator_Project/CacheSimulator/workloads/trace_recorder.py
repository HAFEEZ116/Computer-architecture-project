"""Records the memory accesses made by a workload.

The simulated memory map is also kept here, so that every data structure
has its own address range (1 MB apart, so they never overlap).
"""

BASE_A = 0x100000       # matrix A
BASE_B = 0x200000       # matrix B
BASE_C = 0x300000       # matrix C (result)
BASE_ARRAY = 0x400000   # array
BASE_LIST = 0x500000    # linked list nodes
BASE_SORT = 0x600000    # array being sorted
BASE_TEMP = 0x700000    # temporary array of merge sort

INT_SIZE = 4            # bytes in one integer
NODE_SIZE = 8           # 4 byte value + 4 byte "next" pointer


class TraceRecorder:
    """Writes one line per access: R or W, then the address in hex.

    Lines go straight to the file, so large traces do not fill up RAM.
    """

    def __init__(self, filename):
        self.filename = filename
        self.count = 0

    def __enter__(self):
        self.file = open(self.filename, "w")
        return self

    def __exit__(self, *error):
        self.file.close()

    def read(self, address):
        self.file.write(f"R {address:#x}\n")
        self.count += 1

    def write(self, address):
        self.file.write(f"W {address:#x}\n")
        self.count += 1
