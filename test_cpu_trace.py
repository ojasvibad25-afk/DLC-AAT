# Test cases for cpu_trace.py  (run with:  python3 test_cpu_trace.py)
from cpu_trace import assemble, run, PROGRAM

results = []

def check(no, scenario, expected, observed):
    status = "Pass" if expected == observed else "Fail"
    results.append((no, scenario, expected, observed, status))

def go(lines):
    """Assemble the lines, run them quietly, return regs, mem, pc, cycles."""
    return run([assemble(l) for l in lines], verbose=False)

regs, mem, pc, cyc = go(["LDI R1, 5", "HALT"])
check(1, "LDI R1, 5", "R1 = 5", f"R1 = {regs[1]}")

regs, mem, pc, cyc = go(["LDI R1, 7", "LDI R2, 5", "ADD R3, R1, R2", "HALT"])
check(2, "ADD 7 + 5", "R3 = 12", f"R3 = {regs[3]}")

regs, mem, pc, cyc = go(["LDI R1, 9", "LDI R2, 4", "SUB R3, R1, R2", "HALT"])
check(3, "SUB 9 - 4", "R3 = 5", f"R3 = {regs[3]}")

regs, mem, pc, cyc = go(["LDI R1, 12", "LDI R2, 10", "AND R3, R1, R2", "HALT"])
check(4, "AND 12 & 10", "R3 = 8", f"R3 = {regs[3]}")

regs, mem, pc, cyc = go(["LDI R1, 12", "LDI R2, 10", "OR R3, R1, R2", "HALT"])
check(5, "OR 12 | 10", "R3 = 14", f"R3 = {regs[3]}")

regs, mem, pc, cyc = go(["LDI R1, 42", "MOV R5, R1", "HALT"])
check(6, "MOV R5, R1 (R1=42)", "R5 = 42", f"R5 = {regs[5]}")

regs, mem, pc, cyc = go(["LDI R1, 77", "STORE R1, 20", "LOAD R2, 20", "HALT"])
check(7, "STORE then LOAD address 20", "MEM[20]=77, R2=77", f"MEM[20]={mem[20]}, R2={regs[2]}")

regs, mem, pc, cyc = go(["LDI R1, 1", "JNZ R1, 3", "LDI R2, 99", "HALT"])
check(8, "JNZ taken (R1=1), LDI skipped", "R2 = 0", f"R2 = {regs[2]}")

regs, mem, pc, cyc = go(["LDI R1, 0", "JNZ R1, 3", "LDI R2, 99", "HALT"])
check(9, "JNZ not taken (R1=0)", "R2 = 99", f"R2 = {regs[2]}")

regs, mem, pc, cyc = go(["LDI R1, 3", "LDI R2, 5", "SUB R3, R1, R2", "HALT"])
check(10, "SUB underflow 3 - 5 (8-bit)", "R3 = 254", f"R3 = {regs[3]}")

regs, mem, pc, cyc = go(["LDI R1, 1", "HALT", "LDI R1, 2"])
check(11, "HALT stops execution", "R1 = 1, cycles = 2", f"R1 = {regs[1]}, cycles = {cyc}")

regs, mem, pc, cyc = go(PROGRAM)
check(12, "Summation loop 5+4+3+2+1", "R2 = 15, MEM[16] = 15, R4 = 15",
      f"R2 = {regs[2]}, MEM[16] = {mem[16]}, R4 = {regs[4]}")
check(13, "Cycle count of summation loop", "21 cycles, PC = 9", f"{cyc} cycles, PC = {pc}")

try:
    run([0xF000], verbose=False)
    seen = "No error"
except ValueError:
    seen = "ValueError raised"
check(14, "Illegal opcode F000h", "ValueError raised", seen)

# ---- print the result table
print(f"{'No':<3} {'Scenario':<34} {'Expected':<34} {'Observed':<34} Status")
print("-" * 115)
for r in results:
    print(f"{r[0]:<3} {r[1]:<34} {r[2]:<34} {r[3]:<34} {r[4]}")
print("-" * 115)
passed = sum(1 for r in results if r[4] == "Pass")
print(f"{passed}/{len(results)} tests passed")
