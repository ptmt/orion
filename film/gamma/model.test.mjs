import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { test } from 'node:test';
import assert from 'node:assert/strict';

const page = readFileSync(new URL('./index.html', import.meta.url), 'utf8');
const model = page.match(/<script id="model">([\s\S]*?)<\/script>/)[1];
const { defaults, sequence, validate, state, fps } = runInNewContext(
    model + '\n;({defaults,sequence,validate,state,fps})'
);

test('one distinct fall per crew member and four sequential admissions', () => {
    const d = defaults();
    const cut = sequence(d);
    const falls = cut.filter(s => s.kind === 'fall');
    assert.equal(falls.length, 4);
    assert.deepEqual(new Set(falls.map(s => state(d, cut, s.start).deck)), new Set([1, 3, 5, 6]));
    assert.equal(cut.filter(s => s.kind === 'return').length, 1);
    assert.deepEqual(Array.from(cut.filter(s => s.kind === 'dock'), s => s.who), [0, 1, 2, 3]);
    for (const fall of falls) {
        assert.equal(Math.abs(state(d, cut, fall.start).time), d.delay[fall.who] / fps);
        assert.ok(state(d, cut, fall.end - 1).time >= 1.9);
    }
});

test('reordering passengers, changing cameras and trimming preserve transfer order', () => {
    const d = defaults();
    d.room.reverse();
    d.order = [3, 1, 0, 2];
    d.durations[0] = 8;
    d.durations[1] = 180;
    d.cams[4] = 3;
    const cut = sequence(validate(d));
    let admitted = 0;
    for (const s of cut) {
        for (let frame = s.start; frame < s.end; ++frame) {
            const v = state(d, cut, frame);
            assert.equal(v.index, s.index);
            assert.equal(v.cam, d.cams[s.index]);
            assert.equal(v.delivered, admitted);
            assert.ok(v.u >= 0 && v.u <= 1);
            if (v.kind === 'run' && frame === s.end - 1) assert.equal(v.pos, 4);
            if (v.kind === 'dock') assert.equal(v.who, d.order[admitted]);
        }
        if (s.kind === 'dock') ++admitted;
    }
    assert.equal(admitted, 4);
});

test('invalid takes are rejected before replacing the current edit', () => {
    const d = defaults();
    assert.deepEqual(JSON.parse(JSON.stringify(validate(d))), JSON.parse(JSON.stringify(d)));
    for (const [k,v] of Object.entries({ room:[0,0,1,3], order:[1,2,2,0],
        durations:[-1], delay:[1,2,3,19], cams:[], fall:[0,1,2,4] })) {
        assert.throws(() => validate({...d, [k]:v}));
    }
});
