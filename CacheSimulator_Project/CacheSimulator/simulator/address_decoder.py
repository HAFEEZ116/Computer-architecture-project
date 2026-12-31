"""Address decomposition.

An address is divided like this:

    |        tag        |   index    |   offset    |
"""


class AddressDecoder:
    """Splits byte addresses according to the cache configuration."""

    def __init__(self, config):
        # block_size and num_sets are powers of two,
        # so bit_length() - 1 gives log base 2
        self.offset_bits = config.block_size.bit_length() - 1
        self.index_bits = config.num_sets.bit_length() - 1
        self.tag_bits = config.address_bits - self.index_bits - self.offset_bits
        self.address_limit = 1 << config.address_bits

    def decode(self, address):
        """Return (block_number, tag, set_index, offset)."""
        if address < 0 or address >= self.address_limit:
            raise ValueError(f"Address out of range: {address:#x}")

        # lowest bits: position of the byte inside the block
        offset = address & ((1 << self.offset_bits) - 1)
        # everything above the offset identifies the memory block
        block_number = address >> self.offset_bits
        # lowest bits of the block number select the set
        set_index = block_number & ((1 << self.index_bits) - 1)
        # the remaining high bits are the tag
        tag = block_number >> self.index_bits

        return block_number, tag, set_index, offset
