import sys, subprocess
def play(wavpath):
    if sys.platform == 'darwin':
        subprocess.run(['afplay', wavpath])
    else:
        subprocess.run(['aplay', wavpath])
if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('wav')
    args = p.parse_args()
    play(args.wav)
