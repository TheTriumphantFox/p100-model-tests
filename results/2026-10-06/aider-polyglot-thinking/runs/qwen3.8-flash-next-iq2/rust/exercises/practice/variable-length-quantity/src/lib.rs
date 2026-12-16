#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    IncompleteNumber,
}

/// Convert a list of numbers to a stream of bytes encoded with variable length encoding.
pub fn to_bytes(values: &[u32]) -> Vec<u8> {
    let mut result: Vec<u8> = Vec::new();
    for &value in values {
        // Extract 7-bit groups from least significant to most significant
        let mut groups: Vec<u8> = Vec::new();
        let mut val = value;
        loop {
            let group = (val & 0x7F) as u8;
            val >>= 7;
            groups.push(group);
            if val == 0 {
                break;
            }
        }
        // Reverse so most significant group comes first
        groups.reverse();
        // Set bit 7 on all bytes except the last one
        for i in 0..groups.len() {
            if i < groups.len() - 1 {
                result.push(groups[i] | 0x80);
            } else {
                result.push(groups[i]);
            }
        }
    }
    result
}

/// Given a stream of bytes, extract all numbers which are encoded in there.
pub fn from_bytes(bytes: &[u8]) -> Result<Vec<u32>, Error> {
    let mut result: Vec<u32> = Vec::new();
    let mut value: u32 = 0;
    let mut incomplete = false;

    for &byte in bytes {
        let has_continuation = byte & 0x80 != 0;
        let data = (byte & 0x7F) as u32;
        value = (value << 7) | data;
        if has_continuation {
            incomplete = true;
        } else {
            result.push(value);
            value = 0;
            incomplete = false;
        }
    }

    if incomplete {
        Err(Error::IncompleteNumber)
    } else {
        Ok(result)
    }
}
