"""Calibration report: worlds before/after the clock flash, with traces."""
from .model import FLASH_A, FLASH_B, LABELS, OFFSET_CANDIDATES, World
from .solver import consistent, north_cases, worlds


def show(candidates: list[World]) -> None:
    for world in candidates:
        flag = "consistent" if world.consistent else f"VIOLATED {world.violations}"
        print(f"  d={world.offset}  {LABELS[world.assignment]:32} trips={world.trips}  {flag}")


def main() -> None:
    print("Evidence : desk(A) circle@16:02:10, stripes@16:02:14 | dock(B) north@16:02:23, south@16:02:26")
    print("Constraints: offset d in {5,6,7} (B ahead of A); every trip in [4,11] s; two cases, each once.\n")

    print("BEFORE CALIBRATION (d unknown in {5,6,7}):")
    candidates = worlds(OFFSET_CANDIDATES)
    show(candidates)
    cases = north_cases(candidates)
    print(f"  -> {len(consistent(candidates))} consistent worlds; possible north cases: {sorted(cases)}")
    print("  -> UNDETERMINED: both stories fit the same four stills iff d = 5.")
    print("     RECOMMENDATION: wait for the cheap calibration observation; do NOT recall the van.\n")

    offset = FLASH_B - FLASH_A
    print(f"CALIBRATION FLASH: same flash at 16:03:00 (A) and 16:03:07 (B) -> fixed offset d = {offset}")
    candidates = worlds([offset])
    show(candidates)
    cases = north_cases(candidates)
    print(f"  -> consistent north cases: {sorted(cases)}")
    print("  -> CONCLUSION: the CIRCLE case (projector) went NORTH; stripes (mixer) went south.")
    print("     No recall needed - the north van carries what the north venue needs.")
    print("     Falsification trace: 'stripes->north' needs trips 9-d and 16-d; at d = 7 that")
    print("     is 2 s (< 4 s minimum) - impossible. Timing overrides the volunteer.\n")

    print("BLURRED FLASH (offset only narrowed to {6,7}):")
    cases = north_cases(worlds([6, 7]))
    print(f"  -> consistent north cases: {sorted(cases)} -> still CONCLUSIVE.")
    print("     The exact second only matters for EXCLUDING d = 5; had the blur included 5,")
    print("     the case would be undecidable.\n")

    print("ORDER IS NOT PRESERVED: in the d = 5 'stripes->north' world the striped case leaves")
    print("the desk LATER (16:02:14 vs 16:02:10) but arrives EARLIER - the porters passed each")
    print("other in the corridor. Never assume first-out = first-delivered.")


if __name__ == "__main__":
    main()
