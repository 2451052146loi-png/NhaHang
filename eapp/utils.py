def tinh_hoa_don(chi_tiets, quy_dinh):
    tong_tien_mon = sum(c.so_luong * c.don_gia for c in chi_tiets) if chi_tiets else 0

    giam_gia_rate = quy_dinh.giam_gia if quy_dinh else 0.05
    muc_ap_dung = quy_dinh.muc_ap_dung_giam_gia if quy_dinh else 500000
    vat_rate = quy_dinh.vat if quy_dinh else 0.1

    tien_giam_gia = tong_tien_mon * giam_gia_rate if tong_tien_mon > muc_ap_dung else 0
    sau_giam = tong_tien_mon - tien_giam_gia
    tien_vat = sau_giam * vat_rate
    tong_thanh_toan = sau_giam + tien_vat

    return {
        'tong_tien_mon': tong_tien_mon,
        'tien_giam_gia': tien_giam_gia,
        'tien_vat': tien_vat,
        'tong_thanh_toan': tong_thanh_toan
    }