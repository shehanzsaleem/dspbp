use binrw::io::{Read, Seek};
use binrw::{BinRead, BinResult, BinWrite, Endian};
use num_enum::TryFromPrimitiveError;
#[cfg(feature = "dump")]
use serde::{Deserialize, Serialize};

use super::{
    belt::Belt,
    enums::DSPItem,
    station::Station,
    traits::{BPModelId, ItemId, RecipeId},
    visit::{Visit, Visitor},
};

fn b_is(i: ItemId<u16>, f: fn(&DSPItem) -> bool) -> bool {
    i.try_into().as_ref().map(f).unwrap_or(false)
}

/// In blueprint v1, Unknown param is param_count u32s. In v2, it is param_count bytes (opaque).
#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
#[derive(Clone, Debug, Default, PartialEq)]
pub struct UnknownParamData(pub Vec<u8>);

/// Args for UnknownParamData (version and param_count; building unused but required by derive).
#[derive(Clone, Copy, binrw::NamedArgs)]
pub struct UnknownParamDataArgs {
    pub param_count: usize,
    pub building: super::traits::ItemId<u16>,
    pub version: u32,
}

impl Default for UnknownParamDataArgs {
    fn default() -> Self {
        Self {
            param_count: 0,
            building: super::traits::ItemId(0u16),
            version: 0,
        }
    }
}

impl BinRead for UnknownParamData {
    type Args<'a> = UnknownParamDataArgs;

    fn read_options<R: Read + Seek>(
        reader: &mut R,
        _endian: Endian,
        args: Self::Args<'_>,
    ) -> BinResult<Self> {
        let version = args.version;
        let param_count = args.param_count;
        let byte_count: usize = if version >= 2 {
            param_count
        } else {
            param_count.saturating_mul(4)
        };
        let mut buf = vec![0u8; byte_count];
        reader.read_exact(&mut buf)?;
        Ok(UnknownParamData(buf))
    }
}

impl BinWrite for UnknownParamData {
    type Args<'a> = UnknownParamDataArgs;

    fn write_options<W: binrw::io::Write + Seek>(
        &self,
        writer: &mut W,
        _endian: Endian,
        _args: Self::Args<'_>,
    ) -> BinResult<()> {
        use binrw::io::Write;
        writer.write_all(&self.0)?;
        Ok(())
    }
}

#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
#[derive(BinRead, BinWrite)]
#[br(import { param_count: usize, building: ItemId<u16>, version: u32 })]
#[br(pre_assert(param_count <= 32768))]
pub enum BuildingParam {
    #[br(pre_assert(b_is(building, DSPItem::is_station)))]
    Station(
        #[br(args { is_interstellar: b_is(building, DSPItem::is_interstellar_station), param_count: param_count })]
         Station,
    ),
    #[br(pre_assert(b_is(building, DSPItem::is_belt)))]
    Belt(
        #[br(if(param_count != 0))]
        #[br(args(param_count))]
        Option<Belt>,
    ),
    Unknown(
        #[br(args { param_count, building, version })]
        UnknownParamData,
    ),
}

#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
#[derive(BinRead, BinWrite)]
pub struct BuildingHeader {
    #[br(little)]
    pub index: u32,
    pub area_index: i8,
    #[br(little)]
    pub local_offset_x: f32,
    #[br(little)]
    pub local_offset_y: f32,
    #[br(little)]
    pub local_offset_z: f32,
    #[br(little)]
    pub local_offset_x2: f32,
    #[br(little)]
    pub local_offset_y2: f32,
    #[br(little)]
    pub local_offset_z2: f32,
    #[br(little)]
    pub yaw: f32,
    #[br(little)]
    pub yaw2: f32,
    #[br(little)]
    pub item_id: ItemId<u16>,
    #[br(little)]
    pub model_index: BPModelId<u16>,
    #[br(little)]
    pub output_object_index: u32,
    #[br(little)]
    pub input_object_index: u32,
    pub output_to_slot: i8,
    pub input_from_slot: i8,
    pub output_from_slot: i8,
    pub input_to_slot: i8,
    pub output_offset: i8,
    pub input_offset: i8,
    #[br(little)]
    pub recipe_id: RecipeId<u16>,
    #[br(little)]
    pub filter_id: ItemId<u16>,
    #[br(little)]
    pub parameter_count: u16,
}

fn write_building_param<W: binrw::io::Write + Seek>(
    param: &BuildingParam,
    writer: &mut W,
    endian: Endian,
    (param_count, building, version): (usize, ItemId<u16>, u32),
) -> BinResult<()> {
    use binrw::BinWrite;
    match param {
        BuildingParam::Station(s) => s.write_options(writer, endian, ())?,
        BuildingParam::Belt(b) => b.write_options(writer, endian, ())?,
        BuildingParam::Unknown(u) => {
            let args = UnknownParamDataArgs {
                param_count,
                building,
                version,
            };
            u.write_options(writer, endian, args)?;
        }
    }
    Ok(())
}

#[cfg_attr(feature = "dump", derive(Serialize, Deserialize))]
#[derive(BinRead, BinWrite)]
#[br(import(version: u32))]
#[bw(import(version: u32))]
pub struct Building {
    pub header: BuildingHeader,
    #[br(args {
        param_count: header.parameter_count as usize,
        building: header.item_id,
        version,
    })]
    #[bw(write_with = write_building_param, args(
        header.parameter_count as usize,
        header.item_id,
        version,
    ))]
    pub param: BuildingParam,
}

impl Building {
    pub fn kind(&self) -> Result<DSPItem, TryFromPrimitiveError<DSPItem>> {
        DSPItem::try_from(self.header.item_id)
    }
}

impl Visit for Building {
    fn visit<T: Visitor + ?Sized>(&mut self, visitor: &mut T) {
        match &mut self.param {
            BuildingParam::Station(s) => visitor.visit_station(s),
            BuildingParam::Belt(Some(b)) => visitor.visit_belt(b),
            _ => (),
        }
    }
}
