import sys 
def parse_immediate(imm_str, bits):
    try:
        if imm_str.startswith('-') and len(imm_str) > 1 and imm_str[1] == '0':
            return int(imm_str)  # default base 10
        else:
            return int(imm_str, 0)
    except Exception as e:
        raise ValueError(f"Invalid immediate value '{imm_str}'")

def to_bin(val, bits):
    if val < 0:
        val = 2**bits + val
    return format(val, f'0{bits}b')

def read_file(file):
    with open(file, 'r') as f:
        lines = f.readlines()
    instructions = []
    opcodes = []
    labels = {}
    pc = 0  
    for line in lines:
        line = line.strip()
        if not line:
            continue  
        if ':' in line:
            parts = line.split(':', 1)
            label = parts[0].strip()
            rest = parts[1].strip()
            labels[label] = pc
            if rest == "":
                continue  
            line = rest  
        parts = line.split(None, 1)
        instruction = parts[0]
        operands = []
        if len(parts) > 1:
            operand_string = parts[1]
            for operand in operand_string.split(','):
                operand = operand.strip()
                if '(' in operand and ')' in operand:
                    imm_val, reg = operand.split('(')
                    reg = reg.replace(')', '').strip()
                    operands.append(imm_val.strip())
                    operands.append(reg)
                else:
                    operands.append(operand)
        instructions.append(instruction)
        opcodes.append(operands)
        pc += 4  
    return instructions, opcodes, labels

def instruction_error(instruction):
    if instruction not in Rtype and instruction not in Itype and instruction not in Stype and \
       instruction not in Btype and instruction not in Jtype and instruction not in Utype:
        return f"The instruction '{instruction}' is wrong."
    return None

Rtype = {
    "add": ["0000000", "000", "0110011"],
    "sub": ["0100000", "000", "0110011"],
    "sll": ["0000000", "001", "0110011"],
    "slt": ["0000000", "010", "0110011"],
    "sltu": ["0000000", "011", "0110011"],
    "xor": ["0000000", "100", "0110011"],
    "srl": ["0000000", "101", "0110011"],
    "or":  ["0000000", "110", "0110011"],
    "and": ["0000000", "111", "0110011"]
}

Itype = {
    "addi": ["000", "0010011"],
    "lw":   ["010", "0000011"],
    "jalr": ["000", "1100111"]
}

Stype = {
    "sw":   ["010", "0100011"]
}

Btype = {
    "beq": ["000", "1100011"],
    "bne": ["001", "1100011"],
    "blt": ["100", "1100011"]
}

Jtype = {
    "jal": ["1101111"]
}

Utype = {
    "lui":   "0110111",
    "auipc": "0010111"
}

regs_binary = {
    "zero": "00000", "ra": "00001", "sp": "00010", "gp": "00011", "tp": "00100",
    "t0": "00101", "t1": "00110", "t2": "00111", "s0": "01000", "fp": "01000",
    "s1": "01001", "a0": "01010", "a1": "01011", "a2": "01100", "a3": "01101",
    "a4": "01110", "a5": "01111", "a6": "10000", "a7": "10001", "s2": "10010",
    "s3": "10011", "s4": "10100", "s5": "10101", "s6": "10110", "s7": "10111",
    "s8": "11000", "s9": "11001", "s10": "11010", "s11": "11011", "t3": "11100",
    "t4": "11101", "t5": "11110", "t6": "11111"
}

result = []
if len(sys.argv) != 3:
    print("Usage: python3 Assembler.py input_assembly_code_file_path output_machine_code_file_path")
    sys.exit(1)

input_file = sys.argv[1]
output_file = sys.argv[2]

instructions, opcodes, labels = read_file(input_file)


for a in range(len(instructions)):
    i = instructions[a]
    j = opcodes[a]
    current_pc = a * 4  
    err = instruction_error(i)
    if err:
        result.append(err + f" (At Line {a+1})")
        continue

    if i in Rtype:
        if len(j) != 3:
            result.append(f"Error: {i} expects 3 operands. (At Line {a+1})")
            continue
        if j[0] not in regs_binary or j[1] not in regs_binary or j[2] not in regs_binary:
            result.append(f"Error: Invalid register in {i} at line {a+1}")
            continue
        rd  = regs_binary[j[0]]
        rs1 = regs_binary[j[1]]
        rs2 = regs_binary[j[2]]
        func7, func3, opcode = Rtype[i]
        answer = func7 + rs2 + rs1 + func3 + rd + opcode
        result.append(answer)

    elif i in Itype:
        if i == "lw":
            if len(j) != 3:
                result.append(f"Error: {i} expects 3 operands. (At Line {a+1})")
                continue
            
            if j[0] not in regs_binary or j[2] not in regs_binary:
                result.append(f"Error: Invalid register in {i} at line {a+1}")
                continue
            rd  = regs_binary[j[0]]
            imm_str = j[1]
            rs1 = regs_binary[j[2]]
            try:
                imm_val = parse_immediate(imm_str, 12)
            except ValueError as e:
                result.append(f"Error: {e} in {i} at line {a+1}")
                continue
            imm_bin = to_bin(imm_val, 12)
            func3, opcode = Itype[i]
            answer = imm_bin + rs1 + func3 + rd + opcode
            result.append(answer)
        else:
            if len(j) != 3:
                result.append(f"Error: {i} expects 3 operands. (At Line {a+1})")
                continue
            if j[0] not in regs_binary or j[1] not in regs_binary:
                result.append(f"Error: Invalid register in {i} at line {a+1}")
                continue
            rd  = regs_binary[j[0]]
            rs1 = regs_binary[j[1]]
            imm_str = j[2]
            try:
                imm_val = parse_immediate(imm_str, 12)
            except ValueError as e:
                result.append(f"Error: {e} in {i} at line {a+1}")
                continue
            imm_bin = to_bin(imm_val, 12)
            func3, opcode = Itype[i]
            answer = imm_bin + rs1 + func3 + rd + opcode
            result.append(answer)

    elif i in Stype:
        if len(j) != 3:
            result.append(f"Error: {i} expects 3 operands. (At Line {a+1})")
            continue
        if j[0] not in regs_binary or j[2] not in regs_binary:
            result.append(f"Error: Invalid register in {i} at line {a+1}")
            continue
        rs2 = regs_binary[j[0]]
        rs1 = regs_binary[j[2]]
        imm_str = j[1]
        try:
            imm_val = parse_immediate(imm_str, 12)
        except ValueError as e:
            result.append(f"Error: {e} in {i} at line {a+1}")
            continue
        imm_bin = to_bin(imm_val, 12)
        imm_high = imm_bin[:7]
        imm_low  = imm_bin[7:]
        func3, opcode = Stype[i]
        answer = imm_high + rs2 + rs1 + func3 + imm_low + opcode
        result.append(answer)

    elif i in Btype:
        if len(j) != 3:
            result.append(f"Error: {i} expects 3 operands. (At Line {a+1})")
            continue
        if j[0] not in regs_binary or j[1] not in regs_binary:
            result.append(f"Error: Invalid register in {i} at line {a+1}")
            continue
        rs1 = regs_binary[j[0]]
        rs2 = regs_binary[j[1]]
        imm_str = j[2]
        try:
            imm_val = parse_immediate(imm_str, 12)
        except:
            if imm_str in labels:
                imm_val = labels[imm_str] - current_pc
            else:
                result.append(f"Error: Undefined label '{imm_str}' in {i} at line {a+1}")
                continue
        imm_bin = to_bin(imm_val, 12)
        imm_high = imm_bin[0] + imm_bin[2:8]
        imm_low  = imm_bin[8:12] + imm_bin[1]
        func3, opcode = Btype[i]
        answer = imm_high + rs2 + rs1 + func3 + imm_low + opcode
        result.append(answer)

    elif i in Jtype:
        if len(j) != 2:
            result.append(f"Error: {i} expects 2 operands. (At Line {a+1})")
            continue
        if j[0] not in regs_binary:
            result.append(f"Error: Invalid register in {i} at line {a+1}")
            continue
        rd = regs_binary[j[0]]
        imm_str = j[1]
        try:
            imm_val = parse_immediate(imm_str, 20)
        except:
            if imm_str in labels:
                imm_val = labels[imm_str] - current_pc
            else:
                result.append(f"Error: Undefined label '{imm_str}' in {i} at line {a+1}")
                continue
        imm_bin = to_bin(imm_val, 20)
        imm_enc = imm_bin[0] + imm_bin[10:20] + imm_bin[9] + imm_bin[1:9]
        opcode = Jtype[i][0]
        answer = imm_enc + rd + opcode
        result.append(answer)

    elif i in Utype:
        if len(j) != 2:
            result.append(f"Error: {i} expects 2 operands. (At Line {a+1})")
            continue
        if j[0] not in regs_binary:
            result.append(f"Error: Invalid register in {i} at line {a+1}")
            continue
        rd = regs_binary[j[0]]
        imm_str = j[1]
        try:
            imm_val = parse_immediate(imm_str, 20)
        except ValueError as e:
            result.append(f"Error: {e} in {i} at line {a+1}")
            continue
        imm_bin = to_bin(imm_val, 20)
        opcode = Utype[i]
        answer = imm_bin + rd + opcode
        result.append(answer)

    else:
        result.append(f"Error: Unsupported instruction {i} at line {a+1}")

with open(output_file, 'w') as f:
    for line in result:
        f.write(line + '\n')
