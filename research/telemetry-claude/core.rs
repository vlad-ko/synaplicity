// The same counting core as methods.mjs, in Rust, loaded straight into Node. Standard library only, no packages.
// JavaScript owns all memory. Each call handles a whole correction or a whole answer, never one record.
#![allow(non_camel_case_types, clippy::missing_safety_doc)]
use std::{ffi::c_void, os::raw::c_char, ptr::null_mut, slice::{from_raw_parts, from_raw_parts_mut}};
type P = *mut c_void;
extern "C" {
    fn napi_create_function(e: P, name: *const c_char, len: usize, cb: extern "C" fn(P, P) -> P, data: P, out: *mut P) -> i32;
    fn napi_set_named_property(e: P, obj: P, name: *const c_char, v: P) -> i32;
    fn napi_get_cb_info(e: P, info: P, argc: *mut usize, argv: *mut P, this: *mut P, data: *mut P) -> i32;
    fn napi_get_typedarray_info(e: P, v: P, ty: *mut i32, len: *mut usize, data: *mut P, buf: *mut P, off: *mut usize) -> i32;
    fn napi_get_value_int32(e: P, v: P, out: *mut i32) -> i32;
    fn napi_create_uint32(e: P, v: u32, out: *mut P) -> i32;
}
unsafe fn args<const N: usize>(e: P, info: P) -> [P; N] { let mut a = [null_mut(); N]; let mut n = N; napi_get_cb_info(e, info, &mut n, a.as_mut_ptr(), null_mut(), null_mut()); a }
unsafe fn arr<'a, T>(e: P, v: P) -> &'a mut [T] {
    let (mut ty, mut len, mut d) = (0, 0, null_mut()); let s = napi_get_typedarray_info(e, v, &mut ty, &mut len, &mut d, null_mut(), null_mut());
    if s != 0 || len == 0 { return &mut []; } from_raw_parts_mut(d as *mut T, len)
}
unsafe fn int(e: P, v: P) -> i32 { let mut x = 0; napi_get_value_int32(e, v, &mut x); x }
unsafe fn ret(e: P, v: u32) -> P { let mut o = null_mut(); napi_create_uint32(e, v, &mut o); o }
fn hit(n: u32, slow: u32) -> bool { n > 0 && slow as u64 * 10 >= n as u64 }
// shift(from, to, by, service, bucket, n, slow, cover, total, bad, after): withdraw (+1) or restore (-1) a run of stored groups
extern "C" fn shift(e: P, i: P) -> P { unsafe {
    let a = args::<11>(e, i); let (from, to, by) = (int(e, a[0]) as usize, int(e, a[1]) as usize, int(e, a[2]));
    let (service, bucket, n, slow) = (arr::<u32>(e, a[3]), arr::<u8>(e, a[4]), arr::<u32>(e, a[5]), arr::<u32>(e, a[6]));
    let (cover, total, bad, after) = (arr::<u16>(e, a[7]), arr::<u32>(e, a[8]), arr::<u32>(e, a[9]), arr::<u16>(e, a[10])); let mut moved = 0;
    for g in from..to {
        let old = cover[g]; let new = (old as i32 + by) as u16; cover[g] = new; if (old == 0) == (new == 0) { continue; }
        let (s, b) = (service[g] as usize, bucket[g]); let k = s * 10 + b as usize; moved += 1;
        if new > 0 { total[k] -= n[g]; bad[k] -= slow[g]; } else { total[k] += n[g]; bad[k] += slow[g]; }
        if hit(total[k], bad[k]) { after[s] |= 1 << b } else { after[s] &= !(1 << b) }
    }
    ret(e, moved)
} }
// changes(before, after, out): services whose mask differs, three numbers each
extern "C" fn changes(e: P, i: P) -> P { unsafe {
    let a = args::<3>(e, i); let (x, y, out) = (arr::<u16>(e, a[0]), arr::<u16>(e, a[1]), arr::<u32>(e, a[2])); let (x, y) = (from_raw_parts(x.as_ptr(), x.len()), from_raw_parts(y.as_ptr(), y.len())); let mut k = 0;
    for s in 0..x.len() { if x[s] != y[s] { out[k] = s as u32; out[k + 1] = x[s] as u32; out[k + 2] = y[s] as u32; k += 3; } } ret(e, k as u32)
} }
// summarise(services, slow): walk every modeled reading of the plain workload, as model.mjs does
extern "C" fn summarise(e: P, i: P) -> P { unsafe {
    let a = args::<2>(e, i); let (services, out) = (int(e, a[0]) as u32, arr::<u32>(e, a[1])); let mut read = 0u32;
    for s in 0..services { for b in 0..10u32 { let limit = if (s / 100 + s % 100 + b) % 5 == 0 { 20 } else { 2 }; let mut c = 0;
        for i in 0..1000u32 { let d = if (37 * i + s) % 100 < limit { 800 + i % 200 } else { 50 + i % 70 }; if std::hint::black_box(d) >= 500 { c += 1; } read += 1; } out[(s * 10 + b) as usize] = c; } } ret(e, read)
} }
#[no_mangle] pub extern "C" fn napi_register_module_v1(e: P, exports: P) -> P { unsafe {
    for (name, f) in [("shift\0", shift as extern "C" fn(P, P) -> P), ("changes\0", changes), ("summarise\0", summarise)] {
        let mut o = null_mut(); napi_create_function(e, name.as_ptr() as *const c_char, name.len() - 1, f, null_mut(), &mut o); napi_set_named_property(e, exports, name.as_ptr() as *const c_char, o);
    } } exports }
#[no_mangle] pub extern "C" fn node_api_module_get_api_version_v1() -> i32 { 8 }
