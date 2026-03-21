use std::fmt::Write as _;
use std::io::{Cursor, Read, Write};
use std::str::FromStr;

use crate::data::blueprint::BlueprintData;
use crate::data::visit::{Visit, Visitor};
use crate::error::{some_error, Error};
use base64::engine::GeneralPurpose;
use base64::Engine;
use binrw::{BinReaderExt, BinWrite};
use flate2::read::GzDecoder;
use flate2::write::GzEncoder;
use flate2::Compression;
#[cfg(feature = "dump")]
use serde::{Deserialize, Serialize};

use crate::md5::{Algo, MD5Hash, MD5};

/// Extra CSV header fields introduced in newer DSP versions (e.g. 15-field format).
/// Preserved for round-trip; exact meaning may vary by game version.
#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
pub struct Blueprint {
    /// First header field (0 in legacy format; may be non-zero in newer DSP).
    #[cfg_attr(feature = "dump", serde(default))]
    pub header_fixed0_1: u32,
    pub layout: u32,
    pub icons: [u32; 5],
    pub timestamp: u64,
    pub game_version: String,
    pub icon_text: String,
    /// Second fixed header field (0 in legacy format; may be non-zero in newer DSP).
    #[cfg_attr(feature = "dump", serde(default))]
    pub header_fixed0_2: u32,
    /// Extra header fields between icon_text and desc (present in 15-field format).
    #[cfg_attr(feature = "dump", serde(default))]
    pub extra_header_fields: Vec<String>,
    pub desc: String,
    pub data: BlueprintData,
}

const B64: GeneralPurpose = base64::engine::general_purpose::STANDARD;

impl Blueprint {
    fn int<T: FromStr>(data: &str, what: &str) -> Result<T, Error> {
        str::parse(data).map_err(|_| format!("Failed to parse {}", what).into())
    }

    fn unpack_data(b64data: &str) -> anyhow::Result<(BlueprintData, Vec<u8>)> {
        let zipped_data = B64
            .decode(b64data)
            .map_err(|_| some_error("Failed to base64 decode blueprint"))?;
        let mut d = GzDecoder::new(zipped_data.as_slice());
        let mut data = vec![];
        d.read_to_end(&mut data)?;
        let mut c = Cursor::new(data);
        let out = c.read_le()?;
        Ok((out, c.into_inner()))
    }

    fn hash_str_to_hash(d: &str) -> anyhow::Result<MD5Hash> {
        if d.len() != 32 {
            return Err(some_error(format!(
                "Unexpected hash length, expected 32, got {}",
                d.len()
            )));
        }
        Ok((0..16)
            .map(|x| (2 * x..2 * x + 2))
            .map(|x| &d[x])
            .map(|x| u8::from_str_radix(x, 16))
            .collect::<Result<Vec<_>, _>>()?
            .try_into()
            .unwrap())
    }

    fn hash(data: &str) -> MD5Hash {
        MD5::new(Algo::MD5F).process(data.as_bytes())
    }

    fn pack_data(&self, level: Compression) -> anyhow::Result<String> {
        let mut e = GzEncoder::new(Vec::new(), level);
        let mut ws = Cursor::new(vec![]);
        self.data.write_le(&mut ws)?;
        e.write_all(&ws.into_inner()).unwrap();
        let gzipped_data = e.finish().unwrap();
        Ok(B64.encode(gzipped_data.as_slice()))
    }

    pub fn new(data: &str) -> anyhow::Result<Self> {
        let (me, _) = Self::new_with_raw_bp(data)?;
        Ok(me)
    }

    pub fn new_with_raw_bp(data: &str) -> anyhow::Result<(Self, Vec<u8>)> {
        let data_and_hash: Vec<&str> = data.rsplitn(2, "\"").collect();
        if data_and_hash.len() != 2 {
            return Err(some_error("Did not find hash delimiter"));
        }
        let [mut hash, mut data]: [&str; 2] = data_and_hash.try_into().unwrap();
        hash = hash.trim();
        data = data.trim();

        // NOTICE: we hash the blueprint without the trailing quote!
        let hash = Self::hash_str_to_hash(hash)?;
        let our_hash = Self::hash(data);
        if hash != our_hash {
            return Err(some_error(format!(
                "Blueprint hash does not match calculated hash: {:x?} != {:x?}",
                hash, our_hash
            )));
        }

        const PREFIX: &str = "BLUEPRINT:";
        if data.len() < PREFIX.len() || &data[0..PREFIX.len()] != PREFIX {
            let ml = std::cmp::min(PREFIX.len(), data.len());
            return Err(some_error(format!("Unexpected prefix: {}", &data[0..ml])));
        }
        data = &data[PREFIX.len()..];

        // BLUEPRINT header CSV: 0, layout, icon0..icon4, 0, timestamp, game_version, icon_text,
        // [optional extra fields...], desc"b64data
        // Legacy format: 12 fields. Newer DSP (e.g. 0.10.32): 15 fields (3 extra after icon_text).
        let fields: Vec<&str> = data.split(',').collect();
        if fields.len() < 12 {
            return Err(some_error(format!(
                "Expected at least 12 CSV elements, got {}",
                fields.len()
            )));
        }

        let [fixed0_1, layout]: [&str; 2] = fields[0..2].try_into().unwrap();
        let icons = &fields[2..7];
        let fixed0_2 = fields[7];
        let timestamp = fields[8];
        let game_version = fields[9];
        let icon_text = fields[10];
        let extra_header_fields: Vec<String> = fields[11..fields.len() - 1]
            .iter()
            .map(|s| (*s).to_string())
            .collect();
        let desc_plus_b64data = fields.last().unwrap();
        let [desc, b64data]: [&str; 2] = desc_plus_b64data
            .split('"')
            .collect::<Vec<&str>>()
            .try_into()
            .unwrap();

        let fixed0_1: u32 = Self::int(fixed0_1, "fixed0_1")?;
        let layout = Self::int(layout, "layout")?;
        let icons: Vec<u32> = icons
            .into_iter()
            .map(|x| Self::int(*x, "icon"))
            .collect::<Result<Vec<_>, _>>()?;
        let fixed0_2: u32 = Self::int(fixed0_2, "fixed0_2")?;
        let timestamp = Self::int(timestamp, "timestamp")?;

        let (data, raw_bp) = Self::unpack_data(b64data)?;

        Ok((
            Self {
                header_fixed0_1: fixed0_1,
                layout,
                icons: icons.try_into().unwrap(),
                timestamp,
                game_version: game_version.into(),
                icon_text: icon_text.into(),
                header_fixed0_2: fixed0_2,
                extra_header_fields,
                desc: desc.into(),
                data,
            },
            raw_bp,
        ))
    }
    pub fn into_bp_string(&self, level: u32) -> anyhow::Result<String> {
        let icons = self.icons.map(|x| x.to_string()).join(",");
        let extra = self
            .extra_header_fields
            .iter()
            .map(String::as_str)
            .collect::<Vec<_>>()
            .join(",");
        let mut out = if extra.is_empty() {
            format!(
                "BLUEPRINT:{},{},{},{},{},{},{},{}\"{}",
                self.header_fixed0_1,
                self.layout,
                icons,
                self.header_fixed0_2,
                self.timestamp,
                self.game_version,
                self.icon_text,
                self.desc,
                self.pack_data(Compression::new(level))?
            )
        } else {
            format!(
                "BLUEPRINT:{},{},{},{},{},{},{},{},{}\"{}",
                self.header_fixed0_1,
                self.layout,
                icons,
                self.header_fixed0_2,
                self.timestamp,
                self.game_version,
                self.icon_text,
                extra,
                self.desc,
                self.pack_data(Compression::new(level))?
            )
        };
        let hash = Self::hash(&out);
        write!(&mut out, "\"").unwrap();
        for b in hash {
            write!(&mut out, "{:02X}", b).unwrap();
        }
        Ok(out)
    }

    #[cfg(feature = "dump")]
    pub fn new_from_json(json: &str) -> anyhow::Result<Self> {
        Ok(serde_json::from_str(json)?)
    }

    #[cfg(feature = "dump")]
    pub fn dump_json(&self) -> anyhow::Result<Vec<u8>> {
        Ok(serde_json::to_vec(self)?)
    }

    pub fn get_description(&self) -> anyhow::Result<String> {
        Ok(urlencoding::decode(&self.desc)?.into_owned())
    }

    pub fn set_icon_text(&mut self, text: &str) {
        self.icon_text = urlencoding::encode(text).into_owned();
    }

    pub fn get_icon_text(&self) -> anyhow::Result<String> {
        Ok(urlencoding::decode(&self.icon_text)?.into_owned())
    }
}

impl Visit for Blueprint {
    fn visit<T: Visitor + ?Sized>(&mut self, visitor: &mut T) {
        visitor.visit_blueprint_data(&mut self.data)
    }
}
