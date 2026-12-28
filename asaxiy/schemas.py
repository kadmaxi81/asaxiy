from pydantic import BaseModel, Field, model_validator


class KategoriyaKirish(BaseModel):
    nomi: str = Field(min_length=2)
    tavsifi: str | None = None


class MahsulotKirish(BaseModel):
    kategoriya_id: int = Field(gt=0)
    nomi: str = Field(min_length=2)
    tavsifi: str | None = None
    narxi: int = Field(ge=0)
    ombor_qoldigi: int = Field(default=0, ge=0)


class MahsulotYangilash(BaseModel):
    nomi: str | None = Field(default=None, min_length=2)
    tavsifi: str | None = None
    narxi: int | None = Field(default=None, ge=0)
    ombor_qoldigi: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def kamida_bitta_maydon(self):
        if all(
            qiymat is None
            for qiymat in (
                self.nomi,
                self.tavsifi,
                self.narxi,
                self.ombor_qoldigi,
            )
        ):
            raise ValueError("Kamida bitta maydon kiritilishi kerak")

        return self


class SavatQatori(BaseModel):
    mahsulot_id: int = Field(gt=0)
    soni: int = Field(gt=0)


class BuyurtmaSorovi(BaseModel):
    mijoz_id: int = Field(gt=0)
    qatorlar: list[SavatQatori] = Field(min_length=1)

    @model_validator(mode="after")
    def takroriy_mahsulotlarni_tekshirish(self):
        mahsulot_ids = [
            q.mahsulot_id
            for q in self.qatorlar
        ]

        if len(mahsulot_ids) != len(set(mahsulot_ids)):
            raise ValueError(
                "Bir mahsulot savatda ikki marta takrorlanmasligi kerak"
            )

        return self


# 15-DARS: Telegram bot uchun mijoz ma'lumotlari
class MijozKirish(BaseModel):
    ism: str = Field(min_length=2)
    familiya: str = Field(min_length=2)
    telefon: str = Field(min_length=7)
    manzil: str = Field(min_length=3)