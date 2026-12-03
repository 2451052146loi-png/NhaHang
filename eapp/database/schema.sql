CREATE DATABASE IF NOT EXISTS nhahangdb
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nhahangdb;

CREATE TABLE vai_tro (
  id      INT AUTO_INCREMENT PRIMARY KEY,
  ma_vai_tro VARCHAR(20)  NOT NULL UNIQUE,
  ten_vai_tro VARCHAR(100) NOT NULL
);

CREATE TABLE nhan_vien (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  ho_ten         VARCHAR(100) NOT NULL,
  username       VARCHAR(50)  NOT NULL UNIQUE,
  password       VARCHAR(255) NOT NULL,
  vai_tro_id     INT NOT NULL,
  dang_hoat_dong BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT fk_nv_vaitro FOREIGN KEY (vai_tro_id) REFERENCES vai_tro(id)
);

CREATE TABLE ban (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  so_ban     VARCHAR(10) NOT NULL UNIQUE,
  trang_thai VARCHAR(20) NOT NULL DEFAULT 'TRONG'  -- TRONG, DANG_PHUC_VU
);

CREATE TABLE nhom_mon (
  id       INT AUTO_INCREMENT PRIMARY KEY,
  ten_nhom VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE mon_an (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  ten_mon     VARCHAR(150)  NOT NULL,
  don_gia     DECIMAL(12,2) NOT NULL,
  trang_thai  VARCHAR(20)   NOT NULL DEFAULT 'CON_BAN',  -- CON_BAN, NGUNG_BAN
  nhom_mon_id INT NOT NULL,
  CONSTRAINT chk_mon_an_gia CHECK (don_gia > 0),
  CONSTRAINT fk_mon_an_nhom FOREIGN KEY (nhom_mon_id) REFERENCES nhom_mon(id)
);

CREATE TABLE quy_dinh (
  id                   INT AUTO_INCREMENT PRIMARY KEY,
  vat                  DECIMAL(5,4)  NOT NULL,     -- 0.1000 = 10%
  giam_gia             DECIMAL(5,4)  NOT NULL,     -- 0.0500 = 5%
  muc_ap_dung_giam_gia DECIMAL(12,2) NOT NULL      -- 500000
);

CREATE TABLE phieu_goi_mon (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  ngay_gio_tao  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  trang_thai    VARCHAR(20) NOT NULL DEFAULT 'DANG_MO',  -- DANG_MO, DA_THANH_TOAN
  ban_id        INT NOT NULL,
  nhan_vien_id  INT NOT NULL,

  -- Quy định "mỗi bàn chỉ có 1 phiếu mở": chỉ phiếu DANG_MO mới có giá trị,
  -- các phiếu khác là NULL nên không bị ràng buộc duy nhất.
  ban_dang_mo   INT GENERATED ALWAYS AS
                (IF(trang_thai = 'DANG_MO', ban_id, NULL)) STORED,
  UNIQUE KEY uq_mot_phieu_mo_moi_ban (ban_dang_mo),

  CONSTRAINT fk_phieu_ban      FOREIGN KEY (ban_id)       REFERENCES ban(id),
  CONSTRAINT fk_phieu_nhanvien FOREIGN KEY (nhan_vien_id) REFERENCES nhan_vien(id)
);

CREATE TABLE chi_tiet_phieu_goi_mon (
  id                  INT AUTO_INCREMENT PRIMARY KEY,
  phieu_goi_mon_id    INT NOT NULL,
  mon_an_id           INT NOT NULL,
  so_luong            INT NOT NULL,
  don_gia             DECIMAL(12,2) NOT NULL,
  ghi_chu             VARCHAR(255),
  trang_thai_che_bien VARCHAR(20) NOT NULL DEFAULT 'CHO',  -- CHO, DANG_NAU, HOAN_THANH
  thanh_tien          DECIMAL(14,2) GENERATED ALWAYS AS (so_luong * don_gia) STORED,

  -- Quy định "không ghi trùng món": mỗi cặp (phiếu, món) chỉ 1 dòng
  UNIQUE KEY uq_phieu_mon (phieu_goi_mon_id, mon_an_id),
  CONSTRAINT chk_ct_so_luong CHECK (so_luong > 0),
  CONSTRAINT fk_ct_phieu FOREIGN KEY (phieu_goi_mon_id) REFERENCES phieu_goi_mon(id) ON DELETE CASCADE,
  CONSTRAINT fk_ct_mon   FOREIGN KEY (mon_an_id) REFERENCES mon_an(id),
  INDEX idx_ct_trang_thai (trang_thai_che_bien)
);

CREATE TABLE hoa_don (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  ngay_thanh_toan   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  tong_tien_mon     DECIMAL(14,2) NOT NULL,
  tien_giam_gia     DECIMAL(14,2) NOT NULL DEFAULT 0,
  tien_vat          DECIMAL(14,2) NOT NULL DEFAULT 0,
  tong_thanh_toan   DECIMAL(14,2) NOT NULL,
  phieu_goi_mon_id  INT NOT NULL UNIQUE,           -- 1 phiếu có tối đa 1 hóa đơn
  nhan_vien_id      INT NOT NULL,
  quy_dinh_id       INT NOT NULL,
  CONSTRAINT fk_hd_phieu    FOREIGN KEY (phieu_goi_mon_id) REFERENCES phieu_goi_mon(id),
  CONSTRAINT fk_hd_nhanvien FOREIGN KEY (nhan_vien_id)     REFERENCES nhan_vien(id),
  CONSTRAINT fk_hd_quydinh  FOREIGN KEY (quy_dinh_id)      REFERENCES quy_dinh(id),
  INDEX idx_hd_ngay (ngay_thanh_toan)
);

CREATE TABLE thong_bao (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  noi_dung       VARCHAR(255) NOT NULL,
  thoi_gian      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  da_doc         BOOLEAN NOT NULL DEFAULT FALSE,
  chi_tiet_id    INT NOT NULL,
  nguoi_nhan_id  INT NOT NULL,
  CONSTRAINT fk_tb_chitiet   FOREIGN KEY (chi_tiet_id)   REFERENCES chi_tiet_phieu_goi_mon(id) ON DELETE CASCADE,
  CONSTRAINT fk_tb_nguoinhan FOREIGN KEY (nguoi_nhan_id) REFERENCES nhan_vien(id),
  INDEX idx_tb_chua_doc (nguoi_nhan_id, da_doc)
);