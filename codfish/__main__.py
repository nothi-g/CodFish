import sys
def main():
    if len(sys.argv) < 2:
        print("Usage: codfish <command> [file]")
        return
    print("codfish is alive:", sys.argv[1:])
if __name__ == "__main__":
    main()