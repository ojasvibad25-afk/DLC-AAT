# CA-03 : Instruction Fetch and Execution Trace
# Digital Logic and Computer Architecture (26DC3PCDLC)
#
# A very small CPU simulator. For every instruction it prints the
# Program Counter (PC), the FETCH, the DECODE and the EXECUTE step.
#
# Every instruction is a 16-bit number:
#   ADD/SUB/AND/OR : [opcode 4 bits][rd 4][rs 4][rt 4]
#   MOV            : [opcode 4 bits][rd 4][rs 4][0000]
#   LDI/LOAD/STORE/JNZ : [opcode 4 bits][register 4][number 8 bits]
#   HALT           : [opcode 4 bits][000000000000]

OPCODES = {0: "LDI", 1: "ADD", 2: "SUB", 3: "AND", 4: "OR",
           5: "MOV", 6: "STORE", 7: "LOAD", 8: "JNZ", 9: "HALT"}

PROGRAM = [
    "LDI R1, 5",       # 0 : counter = 5
    "LDI R2, 0",       # 1 : sum = 0
    "LDI R3, 1",       # 2 : constant 1
    "ADD R2, R2, R1",  # 3 : sum = sum + counter
    "SUB R1, R1, R3",  # 4 : counter = counter - 1
    "JNZ R1, 3",       # 5 : go back to address 3 if counter != 0
    "STORE R2, 16",    # 6 : memory[16] = sum
    "LOAD R4, 16",     # 7 : R4 = memory[16]
    "HALT",            # 8 : stop
]


def assemble(line):
    """Turn one line of assembly text into a 16-bit machine word."""
    parts = line.replace(",", " ").split()          # "ADD R2, R2, R1" -> ["ADD","R2","R2","R1"]
    name = parts[0]
    op = list(OPCODES.values()).index(name)         # position in the table = opcode
    nums = [int(p.lstrip("R")) for p in parts[1:]]  # "R2" -> 2 , "16" -> 16
    nums = nums + [0, 0, 0]                         # pad so a, b, c always exist
    a, b, c = nums[0], nums[1], nums[2]
    if name in ("LDI", "LOAD", "STORE", "JNZ"):
        return (op << 12) | (a << 8) | b            # b is the 8-bit number
    return (op << 12) | (a << 8) | (b << 4) | c


def run(words, verbose=True):
    """Run the machine words. Returns (registers, memory, pc, cycles)."""
    regs = [0] * 8          # registers R0-R7
    mem = [0] * 256         # data memory
    pc = 0                  # program counter
    cycle = 0

    while cycle < 200:
        cycle = cycle + 1
        old_pc = pc

        # ---- FETCH : read the instruction, then move PC to the next one
        ir = words[pc]
        pc = pc + 1

        # ---- DECODE : split the 16 bits into opcode and fields
        op = ir >> 12
        a = (ir >> 8) & 0xF
        b = (ir >> 4) & 0xF
        c = ir & 0xF
        num = ir & 0xFF
        if op not in OPCODES:
            raise ValueError("Illegal opcode " + hex(op))
        name = OPCODES[op]
        if name in ("ADD", "SUB", "AND", "OR"):
            text = f"{name} R{a}, R{b}, R{c}"
        elif name == "MOV":
            text = f"MOV R{a}, R{b}"
        elif name == "HALT":
            text = "HALT"
        else:
            text = f"{name} R{a}, {num}"

        # ---- EXECUTE : do the work
        if name == "LDI":
            regs[a] = num
            note = f"R{a} <- {num}"
        elif name == "ADD":
            regs[a] = (regs[b] + regs[c]) & 255          # & 255 keeps 8 bits
            note = f"R{a} <- R{b} + R{c} = {regs[a]}"
        elif name == "SUB":
            regs[a] = (regs[b] - regs[c]) & 255
            note = f"R{a} <- R{b} - R{c} = {regs[a]}"
        elif name == "AND":
            regs[a] = regs[b] & regs[c]
            note = f"R{a} <- R{b} AND R{c} = {regs[a]}"
        elif name == "OR":
            regs[a] = regs[b] | regs[c]
            note = f"R{a} <- R{b} OR R{c} = {regs[a]}"
        elif name == "MOV":
            regs[a] = regs[b]
            note = f"R{a} <- R{b} = {regs[a]}"
        elif name == "STORE":
            mem[num] = regs[a]
            note = f"MEM[{num}] <- R{a} = {regs[a]}"
        elif name == "LOAD":
            regs[a] = mem[num]
            note = f"R{a} <- MEM[{num}] = {regs[a]}"
        elif name == "JNZ":
            if regs[a] != 0:
                pc = num                                  # jump: overwrite PC
                note = f"R{a}={regs[a]} != 0, PC <- {num} (taken)"
            else:
                note = f"R{a}=0, branch not taken"
        else:
            note = "CPU halted"

        # ---- PRINT the trace for this cycle
        if verbose:
            print(f"Cycle {cycle:02d}")
            print(f"  PC     : {old_pc:3d} -> {pc}")
            print(f"  FETCH  : IR <- IMEM[{old_pc}] = {ir:04X}h  ({ir:016b})")
            print(f"  DECODE : opcode={op:X}h -> {text}")
            print(f"  EXEC   : {note}")
            print("  REGS   : " + " ".join(f"R{i}={v:<3d}" for i, v in enumerate(regs)))
            print()

        if name == "HALT":
            break
    return regs, mem, pc, cycle


if __name__ == "__main__":
    words = [assemble(line) for line in PROGRAM]
    print("=" * 62)
    print(" PROGRAM LISTING (assembly -> machine code)")
    print("=" * 62)
    for address in range(len(words)):
        print(f" {address:3d} : {words[address]:04X}h  {words[address]:016b}   {PROGRAM[address]}")
    print("=" * 62 + "\n EXECUTION TRACE\n" + "=" * 62)
    regs, mem, pc, cycles = run(words)
    print("=" * 62)
    print(f" Total instruction cycles : {cycles}")
    print(f" Final registers          : {regs}")
    print(f" MEM[16]                  : {mem[16]}")
    print(f" Final PC                 : {pc}")
    print("=" * 62)
