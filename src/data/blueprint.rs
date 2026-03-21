use binrw::io::{Read, Seek};
use binrw::{BinRead, BinResult, BinWrite, Endian};
#[cfg(feature = "dump")]
use serde::{Deserialize, Serialize};

use crate::data::{area::Area, building::Building};

use super::visit::{Visit, Visitor};

fn read_buildings_with_version<R: Read + Seek>(
    reader: &mut R,
    endian: Endian,
    (count, version): (u32, u32),
) -> BinResult<Vec<Building>> {
    (0..count)
        .map(|_| Building::read_options(reader, endian, (version,)))
        .collect()
}

fn write_buildings_with_version<W: binrw::io::Write + Seek>(
    buildings: &Vec<Building>,
    writer: &mut W,
    endian: Endian,
    args: (u32,), // binrw passes a single arg as (value,)
) -> BinResult<()> {
    let version = args.0;
    for b in buildings {
        b.write_options(writer, endian, (version,))?;
    }
    Ok(())
}

#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
#[derive(BinRead, BinWrite)]
pub struct Header {
    #[br(little)]
    pub version: u32,
    #[br(little)]
    cursor_offset_x: u32,
    #[br(little)]
    cursor_offset_y: u32,
    #[br(little)]
    cursor_target_area: u32,
    #[br(little)]
    dragbox_size_x: u32,
    #[br(little)]
    dragbox_size_y: u32,
    #[br(little)]
    primary_area_index: u32,
    area_count: u8,
}

/// Binary blueprint data (decompressed payload). Header.version 1 = legacy, 2 = newer DSP.
#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
#[derive(BinRead, BinWrite)]
pub struct BlueprintData {
    #[br(assert(header.version >= 1 && header.version <= 2))]
    pub header: Header,
    #[br(count = header.area_count)]
    pub areas: Vec<Area>,
    #[br(little)]
    pub building_count: u32,
    #[br(parse_with = read_buildings_with_version, args(building_count, header.version))]
    #[bw(write_with = write_buildings_with_version, args(header.version))]
    pub buildings: Vec<Building>,
}

impl Visit for BlueprintData {
    fn visit<T: Visitor + ?Sized>(&mut self, visitor: &mut T) {
        for b in self.buildings.iter_mut() {
            visitor.visit_building(b)
        }
    }
}
