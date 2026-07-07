# Results

Generated conversion artifacts are not committed.

Recreate with:

    ./okcids canonicalize INPUT.ids.txt results/out.ids.canon.txt
    ./okcids ascii-to-u32le results/out.ids.canon.txt results/out.ids.u32le
    ./okcids u32le-to-ascii results/out.ids.u32le results/out.ids.from_u32.txt
    ./okcids verify results/out.ids.canon.txt results/out.ids.from_u32.txt
    ./okcids ascii-to-npy results/out.ids.canon.txt results/out.ids.npy --dtype uint32
    ./okcids npy-to-ascii results/out.ids.npy results/out.ids.from_npy.txt
    ./okcids verify results/out.ids.canon.txt results/out.ids.from_npy.txt
