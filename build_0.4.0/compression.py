class DecompressionError(Exception):
    pass


def kosinski_decompress(data, max_output=0x8000):

    src = 0
    dst = bytearray()

    bit_pool = 0
    bit_count = 0

    steps = 0
    max_steps = 500000

    def get_bit():
        nonlocal src, bit_pool, bit_count

        if bit_count == 0:

            if src + 1 >= len(data):
                raise DecompressionError("Unexpected EOF")

            bit_pool = data[src] | (data[src + 1] << 8)

            src += 2
            bit_count = 16

        bit = bit_pool & 1

        bit_pool >>= 1
        bit_count -= 1

        return bit

    try:

        while len(dst) < max_output:

            # Safety protection against malformed data
            steps += 1

            if steps > max_steps:
                raise DecompressionError(
                    "Decompression stopped: too many operations."
                )

            # Literal byte
            if get_bit():

                if src >= len(data):
                    raise DecompressionError("Unexpected EOF")

                dst.append(data[src])
                src += 1

            # Dictionary copy
            else:

                if src + 1 >= len(data):
                    raise DecompressionError("Unexpected EOF")

                low = data[src]
                high = data[src + 1]

                src += 2

                # Distance backwards
                offset = ((high & 0xF8) << 5) | low
                offset += 1

                count = (high & 0x07) + 2

                # Invalid reference = invalid compressed data
                if offset > len(dst):
                    raise DecompressionError(
                        f"Invalid Kosinski offset: {offset}"
                    )

                for _ in range(count):

                    dst.append(dst[-offset])

                    if len(dst) >= max_output:
                        break

        return bytes(dst)

    except DecompressionError:
        raise

    except Exception as e:
        raise DecompressionError(str(e))


def nemesis_decompress(data):
    raise NotImplementedError("Nemesis not implemented yet.")


def enigma_decompress(data):
    raise NotImplementedError("Enigma not implemented yet.")

