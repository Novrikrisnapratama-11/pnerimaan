-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Apr 29, 2026 at 01:47 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_penerimaan_siswa_baru_novrii`
--

-- --------------------------------------------------------

--
-- Table structure for table `calon_siswa_novri`
--

CREATE TABLE `calon_siswa_novri` (
  `id_calon` int(11) NOT NULL,
  `id_user` int(11) DEFAULT NULL,
  `nisn` varchar(20) DEFAULT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `tempat_lahir` varchar(50) DEFAULT NULL,
  `tanggal_lahir` date DEFAULT NULL,
  `jenis_kelamin` enum('L','P') DEFAULT NULL,
  `alamat` text DEFAULT NULL,
  `asal_sekolah` varchar(100) DEFAULT NULL,
  `no_hp` varchar(20) DEFAULT NULL,
  `status_seleksi` enum('menunggu','lulus','tidak_lulus') DEFAULT 'menunggu',
  `status_verifikasi` enum('pending','diterima','ditolak') DEFAULT 'pending',
  `tanggal_daftar` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `dokumen_novri`
--

CREATE TABLE `dokumen_novri` (
  `id_dokumen` int(11) NOT NULL,
  `id_calon` int(11) DEFAULT NULL,
  `kk` varchar(255) DEFAULT NULL,
  `akta` varchar(255) DEFAULT NULL,
  `ktp_ortu` varchar(255) DEFAULT NULL,
  `uploaded_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `hasil_seleksi_novri`
--

CREATE TABLE `hasil_seleksi_novri` (
  `id_hasil` int(11) NOT NULL,
  `id_calon` int(11) DEFAULT NULL,
  `nilai_akhir` float DEFAULT NULL,
  `status` enum('lulus','tidak_lulus') DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `jurusan_novri`
--

CREATE TABLE `jurusan_novri` (
  `id_jurusan` int(11) NOT NULL,
  `nama_jurusan` varchar(100) DEFAULT NULL,
  `kuota` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `nilai_siswa_novri`
--

CREATE TABLE `nilai_siswa_novri` (
  `id_nilai` int(11) NOT NULL,
  `id_siswa` int(11) DEFAULT NULL,
  `pai_s1` float DEFAULT NULL,
  `pkn_s1` float DEFAULT NULL,
  `indo_s1` float DEFAULT NULL,
  `mat_s1` float DEFAULT NULL,
  `ipa_s1` float DEFAULT NULL,
  `ips_s1` float DEFAULT NULL,
  `inggris_s1` float DEFAULT NULL,
  `pai_s2` float DEFAULT NULL,
  `pkn_s2` float DEFAULT NULL,
  `indo_s2` float DEFAULT NULL,
  `mat_s2` float DEFAULT NULL,
  `ipa_s2` float DEFAULT NULL,
  `ips_s2` float DEFAULT NULL,
  `inggris_s2` float DEFAULT NULL,
  `pai_s3` float DEFAULT NULL,
  `pkn_s3` float DEFAULT NULL,
  `indo_s3` float DEFAULT NULL,
  `mat_s3` float DEFAULT NULL,
  `ipa_s3` float DEFAULT NULL,
  `ips_s3` float DEFAULT NULL,
  `inggris_s3` float DEFAULT NULL,
  `pai_s4` float DEFAULT NULL,
  `pkn_s4` float DEFAULT NULL,
  `indo_s4` float DEFAULT NULL,
  `mat_s4` float DEFAULT NULL,
  `ipa_s4` float DEFAULT NULL,
  `ips_s4` float DEFAULT NULL,
  `inggris_s4` float DEFAULT NULL,
  `pai_s5` float DEFAULT NULL,
  `pkn_s5` float DEFAULT NULL,
  `indo_s5` float DEFAULT NULL,
  `mat_s5` float DEFAULT NULL,
  `ipa_s5` float DEFAULT NULL,
  `ips_s5` float DEFAULT NULL,
  `inggris_s5` float DEFAULT NULL,
  `rata_rata` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `orang_tua_novri`
--

CREATE TABLE `orang_tua_novri` (
  `id_orangtua` int(11) NOT NULL,
  `id_calon` int(11) DEFAULT NULL,
  `nama_ayah` varchar(100) DEFAULT NULL,
  `nama_ibu` varchar(100) DEFAULT NULL,
  `pekerjaan` varchar(100) DEFAULT NULL,
  `no_hp` varchar(20) DEFAULT NULL,
  `alamat` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `passing_grade_novri`
--

CREATE TABLE `passing_grade_novri` (
  `id_pg` int(11) NOT NULL,
  `tahun_ajaran` varchar(20) DEFAULT NULL,
  `nilai_minimum` float DEFAULT NULL,
  `kuota` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `siswa_novri`
--

CREATE TABLE `siswa_novri` (
  `id_siswa` int(11) NOT NULL,
  `id_calon` int(11) DEFAULT NULL,
  `nisn` varchar(20) DEFAULT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `asal_sekolah` varchar(100) DEFAULT NULL,
  `status_siswa` enum('aktif','lulus','keluar') DEFAULT 'aktif',
  `id_jurusan` int(11) NOT NULL,
  `tempat_lahir` varchar(100) NOT NULL,
  `tanggal_lahir` date NOT NULL,
  `alamat` varchar(255) NOT NULL,
  `nama_ayah` varchar(100) NOT NULL,
  `nama_ibu` varchar(100) NOT NULL,
  `pekerjaan_ortu` varchar(100) NOT NULL,
  `no_tlp_ortu` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `tbl_users_novri`
--

CREATE TABLE `tbl_users_novri` (
  `id_user` int(11) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `username` varchar(100) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  `role` enum('admin','calon_siswa','siswa') NOT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tbl_users_novri`
--

INSERT INTO `tbl_users_novri` (`id_user`, `nama`, `username`, `password`, `role`, `created_at`) VALUES
(1, 'admin', 'admin', 'scrypt:32768:8:1$MfSk8Goqi1YfSkvk$fe22a217f285ee7c26f2691332a92e1ebec5a4a360844cd179c068a08812059b0b6d12ee60031421544d859efb0a24fc37d3d84a5d32fbbcd3198cc705742d58', 'admin', '2026-04-29 17:19:44'),
(2, 'novri', '10243308', 'scrypt:32768:8:1$Zh5DCS5KmN2CAE1J$20011ab9bbd0d5a2eb246359b73eb7840d1553bf5100b9e3c81ef97a53d667376c73ac83b3a75c6968cae31a4de28d14295a52076b39f4f0d8dd272f046caf17', 'calon_siswa', '2026-04-29 18:15:44');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `calon_siswa_novri`
--
ALTER TABLE `calon_siswa_novri`
  ADD PRIMARY KEY (`id_calon`),
  ADD KEY `id_user` (`id_user`);

--
-- Indexes for table `dokumen_novri`
--
ALTER TABLE `dokumen_novri`
  ADD PRIMARY KEY (`id_dokumen`),
  ADD KEY `id_calon` (`id_calon`);

--
-- Indexes for table `hasil_seleksi_novri`
--
ALTER TABLE `hasil_seleksi_novri`
  ADD PRIMARY KEY (`id_hasil`),
  ADD KEY `id_calon` (`id_calon`);

--
-- Indexes for table `jurusan_novri`
--
ALTER TABLE `jurusan_novri`
  ADD PRIMARY KEY (`id_jurusan`);

--
-- Indexes for table `nilai_siswa_novri`
--
ALTER TABLE `nilai_siswa_novri`
  ADD PRIMARY KEY (`id_nilai`),
  ADD KEY `id_siswa` (`id_siswa`);

--
-- Indexes for table `orang_tua_novri`
--
ALTER TABLE `orang_tua_novri`
  ADD PRIMARY KEY (`id_orangtua`),
  ADD KEY `id_calon` (`id_calon`);

--
-- Indexes for table `passing_grade_novri`
--
ALTER TABLE `passing_grade_novri`
  ADD PRIMARY KEY (`id_pg`);

--
-- Indexes for table `siswa_novri`
--
ALTER TABLE `siswa_novri`
  ADD PRIMARY KEY (`id_siswa`),
  ADD KEY `id_calon` (`id_calon`),
  ADD KEY `id_jurusan` (`id_jurusan`);

--
-- Indexes for table `tbl_users_novri`
--
ALTER TABLE `tbl_users_novri`
  ADD PRIMARY KEY (`id_user`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `calon_siswa_novri`
--
ALTER TABLE `calon_siswa_novri`
  MODIFY `id_calon` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `dokumen_novri`
--
ALTER TABLE `dokumen_novri`
  MODIFY `id_dokumen` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `hasil_seleksi_novri`
--
ALTER TABLE `hasil_seleksi_novri`
  MODIFY `id_hasil` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `jurusan_novri`
--
ALTER TABLE `jurusan_novri`
  MODIFY `id_jurusan` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `nilai_siswa_novri`
--
ALTER TABLE `nilai_siswa_novri`
  MODIFY `id_nilai` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `orang_tua_novri`
--
ALTER TABLE `orang_tua_novri`
  MODIFY `id_orangtua` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `passing_grade_novri`
--
ALTER TABLE `passing_grade_novri`
  MODIFY `id_pg` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `siswa_novri`
--
ALTER TABLE `siswa_novri`
  MODIFY `id_siswa` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `tbl_users_novri`
--
ALTER TABLE `tbl_users_novri`
  MODIFY `id_user` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `calon_siswa_novri`
--
ALTER TABLE `calon_siswa_novri`
  ADD CONSTRAINT `calon_siswa_novri_ibfk_1` FOREIGN KEY (`id_user`) REFERENCES `tbl_users_novri` (`id_user`) ON DELETE CASCADE;

--
-- Constraints for table `dokumen_novri`
--
ALTER TABLE `dokumen_novri`
  ADD CONSTRAINT `dokumen_novri_ibfk_1` FOREIGN KEY (`id_calon`) REFERENCES `calon_siswa_novri` (`id_calon`);

--
-- Constraints for table `hasil_seleksi_novri`
--
ALTER TABLE `hasil_seleksi_novri`
  ADD CONSTRAINT `hasil_seleksi_novri_ibfk_1` FOREIGN KEY (`id_calon`) REFERENCES `calon_siswa_novri` (`id_calon`);

--
-- Constraints for table `nilai_siswa_novri`
--
ALTER TABLE `nilai_siswa_novri`
  ADD CONSTRAINT `nilai_siswa_novri_ibfk_1` FOREIGN KEY (`id_siswa`) REFERENCES `siswa_novri` (`id_siswa`);

--
-- Constraints for table `orang_tua_novri`
--
ALTER TABLE `orang_tua_novri`
  ADD CONSTRAINT `orang_tua_novri_ibfk_1` FOREIGN KEY (`id_calon`) REFERENCES `calon_siswa_novri` (`id_calon`);

--
-- Constraints for table `siswa_novri`
--
ALTER TABLE `siswa_novri`
  ADD CONSTRAINT `fk_jurusan` FOREIGN KEY (`id_jurusan`) REFERENCES `jurusan_novri` (`id_jurusan`),
  ADD CONSTRAINT `siswa_novri_ibfk_1` FOREIGN KEY (`id_calon`) REFERENCES `calon_siswa_novri` (`id_calon`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
