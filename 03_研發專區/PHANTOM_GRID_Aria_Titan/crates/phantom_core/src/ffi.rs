use std::slice;

#[repr(C)]
#[derive(Debug, Copy, Clone)]
pub struct TensorDescriptor {
    pub ptr: *mut f32,
    pub rows: usize,
    pub cols: usize,
    pub stride_row: usize,
    pub stride_col: usize,
}

#[repr(C)]
pub enum PhantomStatus {
    Success = 0,
    NullPointer = 1,
    DimensionMismatch = 2,
    InternalError = 3,
}

#[no_mangle]
pub unsafe extern "C" fn phantom_core_project_constraints(
    desc_in: *const TensorDescriptor,
    desc_out: *mut TensorDescriptor,
    scale_factor: f32,
) -> PhantomStatus {
    if desc_in.is_null() || desc_out.is_null() {
        return PhantomStatus::NullPointer;
    }

    let input = &*desc_in;
    let output = &mut *desc_out;

    if input.ptr.is_null() || output.ptr.is_null() {
        return PhantomStatus::NullPointer;
    }

    if input.rows != output.rows || input.cols != output.cols {
        return PhantomStatus::DimensionMismatch;
    }

    let total_elements = input.rows * input.cols;
    let in_slice = slice::from_raw_parts(input.ptr, total_elements);
    let out_slice = slice::from_raw_parts_mut(output.ptr, total_elements);

    for i in 0..total_elements {
        out_slice[i] = in_slice[i] * scale_factor;
    }

    PhantomStatus::Success
}

#[no_mangle]
pub unsafe extern "C" fn zdr_physical_purge(buf_ptr: *mut u8, len: usize) -> u8 {
    if buf_ptr.is_null() || len == 0 {
        return 0;
    }
    std::ptr::write_bytes(buf_ptr, 0, len);
    1
}

#[no_mangle]
pub unsafe extern "C" fn vector_engine_fast_dot(a: *const f32, b: *const f32, len: usize) -> f32 {
    if a.is_null() || b.is_null() || len == 0 {
        return 0.0;
    }
    let slice_a = slice::from_raw_parts(a, len);
    let slice_b = slice::from_raw_parts(b, len);
    slice_a.iter().zip(slice_b.iter()).map(|(x, y)| x * y).sum()
}
