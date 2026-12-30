// Worker of the Altcha widget. The one of the package needs crypto.subtle, which browsers only offer in HTTPS pages.
const ROUND_CONSTANTS = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
]);
const INITIAL_STATE = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
];
// Numbers tried before checking whether another worker already found the solution
const BATCH_SIZE = 20000;
const schedule = new Uint32Array(64);
const state = new Uint32Array(8);
const encoder = new TextEncoder();
let currentWork = 0;

function rotate(value, bits) {
    return (value >>> bits) | (value << (32 - bits));
}

function sha256(text) {
    const message = encoder.encode(text);
    const padded = new Uint8Array(Math.ceil((message.length + 9) / 64) * 64);
    const view = new DataView(padded.buffer);
    padded.set(message);
    padded[message.length] = 0x80;
    view.setUint32(padded.length - 4, message.length * 8);
    state.set(INITIAL_STATE);

    for (let offset = 0; offset < padded.length; offset += 64) {
        for (let i = 0; i < 16; i++) schedule[i] = view.getUint32(offset + i * 4);
        for (let i = 16; i < 64; i++) {
            const w15 = schedule[i - 15];
            const w2 = schedule[i - 2];
            const s0 = rotate(w15, 7) ^ rotate(w15, 18) ^ (w15 >>> 3);
            const s1 = rotate(w2, 17) ^ rotate(w2, 19) ^ (w2 >>> 10);
            schedule[i] = schedule[i - 16] + s0 + schedule[i - 7] + s1;
        }
        let [a, b, c, d, e, f, g, h] = state;
        for (let i = 0; i < 64; i++) {
            const s1 = rotate(e, 6) ^ rotate(e, 11) ^ rotate(e, 25);
            const t1 = (h + s1 + ((e & f) ^ (~e & g)) + ROUND_CONSTANTS[i] + schedule[i]) | 0;
            const s0 = rotate(a, 2) ^ rotate(a, 13) ^ rotate(a, 22);
            const t2 = (s0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
            h = g;
            g = f;
            f = e;
            e = (d + t1) | 0;
            d = c;
            c = b;
            b = a;
            a = (t1 + t2) | 0;
        }
        state[0] += a;
        state[1] += b;
        state[2] += c;
        state[3] += d;
        state[4] += e;
        state[5] += f;
        state[6] += g;
        state[7] += h;
    }
    return Array.from(state, word => word.toString(16).padStart(8, '0')).join('');
}

async function solve({challenge, salt}, start, max) {
    const work = ++currentWork;
    const startedAt = Date.now();
    for (let number = start; number <= max; number++) {
        if (sha256(salt + number) === challenge) {
            return {number, took: Date.now() - startedAt, worker: true};
        }
        if ((number - start) % BATCH_SIZE === BATCH_SIZE - 1) {
            await new Promise(resolve => setTimeout(resolve));
            if (work !== currentWork) return null;
        }
    }
    return null;
}

onmessage = async event => {
    const {type, payload, start, max} = event.data;
    if (type === 'abort') {
        currentWork++;
    } else if (type === 'work') {
        postMessage(await solve(payload, start, max));
    }
};
