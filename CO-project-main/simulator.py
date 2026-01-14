import sys

def twos_complement(n, num_bits):
    if n < 0:
        n = (1 << num_bits) + n 
    return format(n & ((1 << num_bits) - 1), f'0{num_bits}b')  # uses bitmask to set the length

def to_decimal(binary_str):
    num_bits = len(binary_str)
    decimal = int(binary_str, 2)
    if binary_str[0] == '1':
        decimal -= (1 << num_bits)
    return decimal

def update_reg(reg, value):
    global registers
    if reg == 0:
        print("0 update tried")
        return
    registers[reg] = value

def update_mem(mem, value):
    global memory, stack
    a = (mem - (16**4)) // 4
    if a < 0:
        a = mem
        stack[a] = value
        return True
    elif a < 0 or a > 31:
        return False
    else:
        memory[a] = value
    return True 

def offset(reg, imm):
    if isinstance(imm, str):
        imm = to_decimal(imm)
    return registers[reg] + imm
def fetch_mem(mem):
    global pc
    print(mem)
    m = (mem - (16**4)) // 4
    if m < 0:
        m = mem
        if m in stack.keys():
            return stack[m]
    elif m < 0 or m > 31:
        return f"Error"
    else:
        return memory[m]

def lw(reg, val):
    global registers
    registers[reg] = val

def r_type(curr):
    global registers, pc
    opcode = curr[-7:]
    rd = curr[-12:-7]
    fn3 = curr[-15:-12]
    fn7 = curr[-32:-25]
    rs1 = int(curr[-20:-15], 2)
    rs2 = int(curr[-25:-20], 2)
    a = None

    if fn3 == "000":  # add_sub
        if fn7 == "0000000":
            a = registers[rs1] + registers[rs2]
        elif fn7 == "0100000":
            a = registers[rs1] - registers[rs2]
    elif fn3 == "010":  # slt
        if fn7 == "0000000":
            a = 1 if registers[rs1] < registers[rs2] else 0
    elif fn3 == "101":  # srl
        if fn7 == "0000000":
            a = registers[rs1] >> registers[rs2]
    elif fn3 == "110":  # or
        if fn7 == "0000000":
            a = registers[rs1] | registers[rs2]
    elif fn3 == "111":  # and
        if fn7 == "0000000":
            a = registers[rs1] & registers[rs2]
    else:
        a = None
    if a is not None:
        update_reg(int(rd, 2), a)
    else:
        print("ERROR")

def i_type(curr):
    global pc, registers
    opcode = curr[-7:]
    rd = curr[-12:-7]
    fn3 = curr[-15:-12]
    rs1 = curr[-20:-15]
    imm = curr[-32:-20]
    rd = int(rd, 2)
    rs1 = int(rs1, 2)
    itp = {"0000011": "lw", "0010011": "addi", "1100111": "jalr"}
    flag = False
    s = itp.get(opcode, "INVALID")
    imm = to_decimal(imm)
    if s == "lw" and fn3 == "010":
        val = fetch_mem(offset(rs1, imm))
        print(val, offset(rs1, imm))
        if isinstance(val, str):
            flag = f"Memory error in line {pc+1}"
        else:
            lw(rd, val)
            flag = True
    elif s == "addi" and fn3 == "000":
        flag = update_reg(rd, registers[rs1] + imm)
        if flag == False:
            flag = f"Invalid rd {pc+1}"
    elif s == "jalr" and fn3 == "000":
        update_reg(rd, (pc + 1) * 4)
        target = (registers[rs1] + imm) & ~1
        pc = target // 4 - 1
    if flag == False or isinstance(flag, str):
        if flag == False:
            return "Error"
        return False, flag
    else:
        return True

def s_type(curr):
    global registers
    opcode = curr[-7:]
    fn3 = curr[-15:-12]
    rs1 = curr[-20:-15]
    rs2 = curr[-25:-20]
    imm = curr[-32:-25] + curr[-12:-7]
    rs2 = int(rs2, 2)
    rs1 = int(rs1, 2)
    if fn3 == '010':
        mem_loc = offset(rs1, imm)
        # print("mem_loc", mem_loc)
        return update_mem(mem_loc, registers[rs2]), "Error in s type"

def b_type(curr):
    global registers, pc, halt
    opcode = curr[-7:]
    fn3 = curr[-15:-12]
    rs1 = curr[-20:-15]
    rs2 = curr[-25:-20]
    rs1 = int(rs1, 2)
    rs2 = int(rs2, 2)
    imm = curr[0] + curr[-8] + curr[-31:-25] + curr[-12:-8]
    imm = to_decimal(imm)
    if fn3 == "000":  # beq
        if registers[rs1] == registers[rs2]:
            if registers[rs1] == 0 and imm == 0:
                halt = True
                pc -= 1
                return True
            pc += (imm // 2) - 1
    elif fn3 == "001":
        if registers[rs1] != registers[rs2]:
            pc += (imm // 2) - 1
    return True
def j_type(curr):
    global registers, pc
    opcode = curr[-7:]
    rd = curr[-12:-7]
    imm = curr[0] + curr[-21:-12] + curr[-21] + curr[-31:-21]
    rd = int(rd, 2)
    update_reg(rd, (pc+1)*4)
    pc = (pc + (to_decimal(imm) // 2)) - 1

def main():
    global registers, memory, stack, pc, halt
    # Initialize global variables (data stored as decimals)
    registers = [0 for i in range(32)]
    memory = [0 for i in range(32)]
    stack = {}
    registers[2] = 380

    lst = []
    infile = sys.argv[1]
    outfile = sys.argv[2]
    with open(infile, "r") as f:
        lines = f.readlines()
        lst = [line.strip("\n") for line in lines]
    n = len(lst)

    outp = ""
    pc = 0
    halt = False
    while pc < n:
        curr = lst[pc]
        opcode = curr[-7:]
        if opcode == "0110011":
            r_type(curr)
        elif opcode == "0000011" or opcode == "0010011" or opcode == "1100111":
            i_type(curr)
        elif opcode == "0100011":
            s_type(curr)
        elif opcode == "1100011":       
            b_type(curr)
        elif opcode == "1101111":
            j_type(curr)
        else:
            print("Invalid opcode")
            halt = True
        pc += 1 
        outp += f"0b{twos_complement(pc * 4, 32)}"
        for i in range(32):
            outp += f" 0b{twos_complement(registers[i], 32)}"
        outp += "\n"
        if halt:
            break
    a = 16**4
    for i in range(32):
        outp += f"0x{a:08X}:0b{twos_complement(memory[i], 32)}\n"
        a += 4
    with open(outfile, "w") as f:
        f.write(outp)

if __name__ == "__main__":
    main()