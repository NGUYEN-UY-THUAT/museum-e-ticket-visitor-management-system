/*M!999999\- enable the sandbox mode */ 

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
DROP TABLE IF EXISTS `app_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `app_config` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `data` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`data`)),
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `app_config` WRITE;
/*!40000 ALTER TABLE `app_config` DISABLE KEYS */;
INSERT INTO `app_config` VALUES
(1,'settings','{\"museum_name\": \"C\\u1ed5ng V\\u00e9 B\\u1ea3o t\\u00e0ng Di s\\u1ea3n Qu\\u1ed1c gia\", \"address\": \"01 Tr\\u00e0ng Ti\\u1ec1n, Qu\\u1eadn Ho\\u00e0n Ki\\u1ebfm, TP. H\\u00e0 N\\u1ed9i\", \"hotline\": \"1900 8899\", \"email\": \"hotro@baotangdisan.gov.vn\", \"slot_capacity\": 60, \"open_time\": \"08:00\", \"close_time\": \"17:00\", \"closed_day\": \"Th\\u1ee9 Hai\", \"daily_capacity\": 1500}','2026-12-17 21:04:17.040692');
/*!40000 ALTER TABLE `app_config` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=73 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES
(1,'Can add content type',1,'add_contenttype'),
(2,'Can change content type',1,'change_contenttype'),
(3,'Can delete content type',1,'delete_contenttype'),
(4,'Can view content type',1,'view_contenttype'),
(5,'Can add permission',2,'add_permission'),
(6,'Can change permission',2,'change_permission'),
(7,'Can delete permission',2,'delete_permission'),
(8,'Can view permission',2,'view_permission'),
(9,'Can add group',3,'add_group'),
(10,'Can change group',3,'change_group'),
(11,'Can delete group',3,'delete_group'),
(12,'Can view group',3,'view_group'),
(13,'Can add user',4,'add_user'),
(14,'Can change user',4,'change_user'),
(15,'Can delete user',4,'delete_user'),
(16,'Can view user',4,'view_user'),
(17,'Can add config entry',5,'add_configentry'),
(18,'Can change config entry',5,'change_configentry'),
(19,'Can delete config entry',5,'delete_configentry'),
(20,'Can view config entry',5,'view_configentry'),
(21,'Can add user',6,'add_user'),
(22,'Can change user',6,'change_user'),
(23,'Can delete user',6,'delete_user'),
(24,'Can view user',6,'view_user'),
(25,'Can add museum',7,'add_museum'),
(26,'Can change museum',7,'change_museum'),
(27,'Can delete museum',7,'delete_museum'),
(28,'Can view museum',7,'view_museum'),
(29,'Can add ticket',8,'add_ticket'),
(30,'Can change ticket',8,'change_ticket'),
(31,'Can delete ticket',8,'delete_ticket'),
(32,'Can view ticket',8,'view_ticket'),
(33,'Can add checkin',9,'add_checkin'),
(34,'Can change checkin',9,'change_checkin'),
(35,'Can delete checkin',9,'delete_checkin'),
(36,'Can view checkin',9,'view_checkin'),
(37,'Can add ticket request',10,'add_ticketrequest'),
(38,'Can change ticket request',10,'change_ticketrequest'),
(39,'Can delete ticket request',10,'delete_ticketrequest'),
(40,'Can view ticket request',10,'view_ticketrequest'),
(41,'Can add ticket type',11,'add_tickettype'),
(42,'Can change ticket type',11,'change_tickettype'),
(43,'Can delete ticket type',11,'delete_tickettype'),
(44,'Can view ticket type',11,'view_tickettype'),
(45,'Can add time slot',12,'add_timeslot'),
(46,'Can change time slot',12,'change_timeslot'),
(47,'Can delete time slot',12,'delete_timeslot'),
(48,'Can view time slot',12,'view_timeslot'),
(49,'Can add event',13,'add_event'),
(50,'Can change event',13,'change_event'),
(51,'Can delete event',13,'delete_event'),
(52,'Can view event',13,'view_event'),
(53,'Can add event registration',14,'add_eventregistration'),
(54,'Can change event registration',14,'change_eventregistration'),
(55,'Can delete event registration',14,'delete_eventregistration'),
(56,'Can view event registration',14,'view_eventregistration'),
(57,'Can add visitor group',15,'add_visitorgroup'),
(58,'Can change visitor group',15,'change_visitorgroup'),
(59,'Can delete visitor group',15,'delete_visitorgroup'),
(60,'Can view visitor group',15,'view_visitorgroup'),
(61,'Can add survey',16,'add_survey'),
(62,'Can change survey',16,'change_survey'),
(63,'Can delete survey',16,'delete_survey'),
(64,'Can view survey',16,'view_survey'),
(65,'Can add customer',17,'add_customer'),
(66,'Can change customer',17,'change_customer'),
(67,'Can delete customer',17,'delete_customer'),
(68,'Can view customer',17,'view_customer'),
(69,'Can add contact message',18,'add_contactmessage'),
(70,'Can change contact message',18,'change_contactmessage'),
(71,'Can delete contact message',18,'delete_contactmessage'),
(72,'Can view contact message',18,'view_contactmessage');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `checkins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `checkins` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `gate` varchar(20) NOT NULL,
  `result` varchar(20) NOT NULL,
  `checked_at` datetime(6) NOT NULL,
  `checked_by` bigint(20) DEFAULT NULL,
  `ticket_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `checkins_checked_by_550ece45_fk_users_id` (`checked_by`),
  KEY `checkins_ticket_id_549dcdf0_fk_tickets_id` (`ticket_id`),
  CONSTRAINT `checkins_checked_by_550ece45_fk_users_id` FOREIGN KEY (`checked_by`) REFERENCES `users` (`id`),
  CONSTRAINT `checkins_ticket_id_549dcdf0_fk_tickets_id` FOREIGN KEY (`ticket_id`) REFERENCES `tickets` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `checkins` WRITE;
/*!40000 ALTER TABLE `checkins` DISABLE KEYS */;
INSERT INTO `checkins` VALUES
(1,'TK8B2Y0RW3','Cổng chính','ok','2026-12-18 02:15:00.000000',2,2);
/*!40000 ALTER TABLE `checkins` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `contact_messages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `contact_messages` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `topic` varchar(50) NOT NULL,
  `ticket_code` varchar(20) NOT NULL,
  `message` longtext NOT NULL,
  `status` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `contact_messages` WRITE;
/*!40000 ALTER TABLE `contact_messages` DISABLE KEYS */;
/*!40000 ALTER TABLE `contact_messages` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `customers` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `google_id` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  KEY `customers_phone_efc18b6d` (`phone`),
  KEY `customers_google_id_04299693` (`google_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `customers` WRITE;
/*!40000 ALTER TABLE `customers` DISABLE KEYS */;
INSERT INTO `customers` VALUES
(1,'Nguyễn Văn An','an@gmail.com','0901234567','pbkdf2_sha256$1000000$7OUwTe11lIdbpEP1scaN8U$esuAfZS7ByKH8qXNpAHBQLIZtEFrQVIYhrF7IB/rkDk=',NULL,'2026-11-18 01:00:00.000000');
/*!40000 ALTER TABLE `customers` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES
(3,'auth','group'),
(2,'auth','permission'),
(4,'auth','user'),
(1,'contenttypes','contenttype'),
(5,'core','configentry'),
(6,'core','user'),
(17,'customers','customer'),
(13,'events','event'),
(14,'events','eventregistration'),
(15,'groups','visitorgroup'),
(7,'museums','museum'),
(18,'support','contactmessage'),
(16,'surveys','survey'),
(9,'tickets','checkin'),
(8,'tickets','ticket'),
(10,'tickets','ticketrequest'),
(11,'tickets','tickettype'),
(12,'tickets','timeslot');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES
(1,'contenttypes','0001_initial','2026-12-17 21:04:15.693594'),
(2,'contenttypes','0002_remove_content_type_name','2026-12-17 21:04:15.700591'),
(3,'auth','0001_initial','2026-12-17 21:04:15.738671'),
(4,'auth','0002_alter_permission_name_max_length','2026-12-17 21:04:15.745183'),
(5,'auth','0003_alter_user_email_max_length','2026-12-17 21:04:15.750274'),
(6,'auth','0004_alter_user_username_opts','2026-12-17 21:04:15.753856'),
(7,'auth','0005_alter_user_last_login_null','2026-12-17 21:04:15.759839'),
(8,'auth','0006_require_contenttypes_0002','2026-12-17 21:04:15.760308'),
(9,'auth','0007_alter_validators_add_error_messages','2026-12-17 21:04:15.763624'),
(10,'auth','0008_alter_user_username_max_length','2026-12-17 21:04:15.768235'),
(11,'auth','0009_alter_user_last_name_max_length','2026-12-17 21:04:15.772513'),
(12,'auth','0010_alter_group_name_max_length','2026-12-17 21:04:15.777671'),
(13,'auth','0011_update_proxy_permissions','2026-12-17 21:04:15.780705'),
(14,'auth','0012_alter_user_first_name_max_length','2026-12-17 21:04:15.787193'),
(15,'core','0001_initial','2026-12-17 21:04:15.791277'),
(16,'core','0002_staff_fields','2026-12-17 21:04:15.797640'),
(17,'customers','0001_initial','2026-12-17 21:04:15.803894'),
(18,'museums','0001_initial','2026-12-17 21:04:15.806748'),
(19,'events','0001_initial','2026-12-17 21:04:15.819965'),
(20,'events','0002_registration_checked_in_at','2026-12-17 21:04:15.825980'),
(21,'groups','0001_initial','2026-12-17 21:04:15.840556'),
(22,'groups','0002_staff_fields','2026-12-17 21:04:15.854307'),
(23,'support','0001_initial','2026-12-17 21:04:15.857471'),
(24,'surveys','0001_initial','2026-12-17 21:04:15.867809'),
(25,'tickets','0001_initial','2026-12-17 21:04:15.952484');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `event_registrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `event_registrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `phone` varchar(20) NOT NULL,
  `attendees` int(10) unsigned NOT NULL CHECK (`attendees` >= 0),
  `checked_in` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `event_id` bigint(20) NOT NULL,
  `checked_in_at` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `event_registrations_event_id_b51a8773_fk_events_id` (`event_id`),
  CONSTRAINT `event_registrations_event_id_b51a8773_fk_events_id` FOREIGN KEY (`event_id`) REFERENCES `events` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `event_registrations` WRITE;
/*!40000 ALTER TABLE `event_registrations` DISABLE KEYS */;
INSERT INTO `event_registrations` VALUES
(1,'EV1K2L3M','Nguyễn Văn An','an@gmail.com','0901234567',2,0,'2026-12-17 01:00:00.000000',1,NULL),
(2,'EV2N4P6Q','Trần Hà','ha.tran@gmail.com','0904776331',1,0,'2026-12-16 01:00:00.000000',1,NULL),
(3,'EV3R5S7T','Lê Minh','minh.le@gmail.com','0911223344',3,0,'2026-12-15 01:00:00.000000',1,NULL),
(4,'EV4U6V8W','Mai Lan','lan.mai@gmail.com','0922334455',2,0,'2026-12-17 01:00:00.000000',1,NULL),
(5,'EV5X7Y9Z','Hoàng Vy','vy.hoang@gmail.com','0933445566',1,0,'2026-12-16 01:00:00.000000',1,NULL),
(6,'EV6A8B1C','Đỗ Quang','quang.do@gmail.com','0944556677',2,0,'2026-12-15 01:00:00.000000',1,NULL),
(7,'EV7D9E2F','Phan Thanh Tâm','tam.phan@gmail.com','0955667788',1,0,'2026-12-17 01:00:00.000000',2,NULL);
/*!40000 ALTER TABLE `event_registrations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `events` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `description` longtext NOT NULL,
  `location` varchar(200) NOT NULL,
  `image_url` varchar(500) NOT NULL,
  `start_time` datetime(6) NOT NULL,
  `end_time` datetime(6) NOT NULL,
  `capacity` int(10) unsigned NOT NULL CHECK (`capacity` >= 0),
  `registered` int(10) unsigned NOT NULL CHECK (`registered` >= 0),
  `status` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `museum_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `events_museum_id_dcbb1fe9_fk_museums_id` (`museum_id`),
  CONSTRAINT `events_museum_id_dcbb1fe9_fk_museums_id` FOREIGN KEY (`museum_id`) REFERENCES `museums` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `events` WRITE;
/*!40000 ALTER TABLE `events` DISABLE KEYS */;
INSERT INTO `events` VALUES
(1,'Triển lãm Gốm cổ Việt Nam','Trưng bày hơn 200 hiện vật gốm từ thế kỷ XI-XIX.','Phòng trưng bày 2','','2026-12-21 02:00:00.000000','2026-12-21 10:00:00.000000',100,11,'upcoming','2026-12-17 21:04:17.030924',1),
(2,'Tọa đàm: Di sản văn hóa số','Chia sẻ về số hóa hiện vật bảo tàng.','Hội trường','','2026-12-25 07:00:00.000000','2026-12-25 09:30:00.000000',60,1,'upcoming','2026-12-17 21:04:17.030945',1),
(3,'Workshop vẽ tranh Đông Hồ','Trải nghiệm in tranh dân gian.','Sân trong','','2026-12-14 01:30:00.000000','2026-12-14 04:30:00.000000',30,30,'finished','2026-12-17 21:04:17.030959',1);
/*!40000 ALTER TABLE `events` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `museums`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `museums` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `city_code` varchar(20) NOT NULL,
  `category_code` varchar(20) NOT NULL,
  `badge_label` varchar(100) NOT NULL,
  `badge_icon` varchar(50) NOT NULL,
  `description` longtext NOT NULL,
  `address` varchar(255) NOT NULL,
  `open_time` time(6) NOT NULL,
  `close_time` time(6) NOT NULL,
  `open_days` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`open_days`)),
  `min_price` decimal(12,0) NOT NULL,
  `rating` decimal(2,1) NOT NULL,
  `review_count` int(11) NOT NULL,
  `image_url` varchar(500) NOT NULL,
  `latitude` double DEFAULT NULL,
  `longitude` double DEFAULT NULL,
  `status` varchar(10) NOT NULL,
  `slot_capacity` int(10) unsigned NOT NULL CHECK (`slot_capacity` >= 0),
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `museums` WRITE;
/*!40000 ALTER TABLE `museums` DISABLE KEYS */;
INSERT INTO `museums` VALUES
(1,'Bảo tàng Lịch sử Quốc gia','hanoi','history','Di sản quốc gia','stars','Nơi lưu giữ pho sử vàng của dân tộc Việt từ thời tiền sơ sử qua các triều đại phong kiến đến thời hiện đại với hơn 200.000 hiện vật quý hiếm.','01 Tràng Tiền, Quận Hoàn Kiếm, Hà Nội','08:00:00.000000','17:00:00.000000','[2, 3, 4, 5, 6, 0]',40000,4.9,1250,'https://lh3.googleusercontent.com/aida-public/AB6AXuAdcD63ZsNrwhbXnJdkXg3XhtRX6n00BbBzCrI1fcJ05Pla49wJWSpxqZvcC0TFDYd0K2YSajyzsN9hosRAoEAtLoCFeXX1bvuDiHbCefxt5lIY6cNDMKC_g_9Rix1VbJ_4bEhaWC1_K8WOslP0YR677HTqntesBk5K8ud_Oxp7E2blR778PorGE-7GwLQkHTUoMGALwtcfiEfiV5Zei68yv5Sm8HmhulHjpxWDOelVqLan5YJ2_N2S',21.0245,105.8591,'open',60,'2026-12-17 21:04:17.024055'),
(2,'Bảo tàng Mỹ thuật Việt Nam','hanoi','art','Mỹ thuật & Điêu khắc','palette','Kho tàng bảo vật quốc gia mỹ thuật với tuyệt tác tranh sơn mài, lụa cổ, tượng Phật Bà Quan Âm nghìn mắt nghìn tay và tác phẩm hiện đại.','66 Nguyễn Thái Học, Ba Đình, Hà Nội','08:30:00.000000','17:30:00.000000','[0, 1, 2, 3, 4, 5, 6]',40000,4.8,980,'https://lh3.googleusercontent.com/aida-public/AB6AXuBEnMyD52ldQ31E579GK45QqUMe3N5UDopKuCXdSGfQcs1RsXDhBryNoNDnQJw1qd8m_ECFHHUupdpxWcfJqX5ye672Az8O_MIoixhx-VWaZoNUAuSSDepma93fT1sXcaax57EzPxkmuPP2KLk4PNMzsWl2HHJGCqaVHgeImeKNm8ML8-pn23rgnuwrtwugc-C8dG8eYDPprdGM3CxsnhP3zcZx-aqugtMvHQbH21_FHT42A4vISkv5',21.0307,105.837,'open',60,'2026-12-17 21:04:17.024091'),
(3,'Bảo tàng Dân tộc học Việt Nam','hanoi','ethnology','Không gian Trải nghiệm','diversity_3','Khám phá không gian văn hóa đa sắc màu của 54 dân tộc anh em qua nhà Trống Đồng, kiến trúc thực cảnh ngoài trời và múa rối nước.','Nguyễn Văn Huyên, Cầu Giấy, Hà Nội','08:30:00.000000','17:30:00.000000','[2, 3, 4, 5, 6, 0]',40000,4.9,2400,'https://lh3.googleusercontent.com/aida-public/AB6AXuC2ADiLPS7NwWPKJw-aor_MafpbG4NM_uBhvEyqUcoD0FSpdoR261aYH7BmOppTImnwkkn5HYVukU-x9Iym50wgbHIxF5XafZnkd5rDOUpARLwAURvapI3kGcLflkyBtubXOuo2J4HCB1BtuqFRHYw0lu_iYt__Gao9JCBlMuDXfmd1bshTTU3j1ShlRJAE_v-EhLt0jwTyKCqIwtZr_fjbriZjElngkxV_x6iZ92_64Or4ev_llqBm',21.0406,105.7986,'open',60,'2026-12-17 21:04:17.024112'),
(4,'Bảo tàng Cổ vật Cung đình Huế','hue','history','Di sản Cố đô','fort','Trưng bày hàng ngàn ngọc tỉ, long bào, đồ ngự dụng gốm sứ ký kiểu và kiệu rồng tráng lệ thời 13 triều vua triều Nguyễn.','03 Lê Trực, Phường Đông Ba, TP. Huế','07:00:00.000000','17:30:00.000000','[0, 1, 2, 3, 4, 5, 6]',50000,4.8,850,'https://lh3.googleusercontent.com/aida-public/AB6AXuA1aBlxaNSvYW_lmHE8dFtq5lBnYj-YSbuMN44cFC7CHktVLXoxxK5koMiTuYI8kBy_afdWT0OMwnD8lkMdaplZY5NVSNxkZdqubirrwqNkljNCSIQoeF5mURYkZDPHfzYceI-SlgeJi8oveeGZR4moGuTdkiecrf5u6cxmyw3XRyvuqIkbedFqvBUD3PjM3wPqibwxfOyk1btYDDvQyp4Yes1oI8Q49R9nBCQQrIJNeSLqpulLzffq',16.4734,107.5823,'open',60,'2026-12-17 21:04:17.024129'),
(5,'Bảo tàng Chứng tích Chiến tranh','hcm','war','Di tích Lịch sử','flag','Điểm đến giáo dục lòng yêu chuộng hòa bình, nơi lưu giữ hơn 20.000 tài liệu, phim ảnh và hiện vật chấn động lòng người.','28 Võ Văn Tần, Quận 3, TP. Hồ Chí Minh','07:30:00.000000','17:30:00.000000','[0, 1, 2, 3, 4, 5, 6]',40000,4.9,3100,'https://lh3.googleusercontent.com/aida-public/AB6AXuAseuLrKTwY3WCe_3xB8hNZrsMrHIIi_6A71WDNCYYuY32Dk34baj5hMNX9SbVP2Uzr4uS_z0IvyX1ncdfw9GERakGWeC1ECpuavOLhsBBV9XDHNLg__fqaVz6l8HdHm311KTNu95a8iQ3fzMeDEoydCX3eSLg8ufpVOK4e06ZjwCc0KwzL_oQWi1Oi2zFEsc_MLgkWo8cZj6DZJEKSb18Wgsc1ZvZN7F4g4dObonRzrTgZhk2ubdZ1',10.7795,106.6922,'open',60,'2026-12-17 21:04:17.024146'),
(6,'Bảo tàng Điêu khắc Chăm Đà Nẵng','danang','art','Kiến trúc & Điêu khắc','temple_hindu','Bộ sưu tập hiện vật điêu khắc tôn giáo bằng sa thạch và đất nung Champa phong phú nhất thế giới từ thế kỷ thứ VII đến thế kỷ XV.','Số 02 đường 2 Tháng 9, Hải Châu, Đà Nẵng','07:30:00.000000','17:00:00.000000','[0, 1, 2, 3, 4, 5, 6]',60000,4.7,720,'https://lh3.googleusercontent.com/aida-public/AB6AXuBXpq_h1TfPPhrNlLBwf7JjgdHmpTPYtwmSVuzGzpq3A48IinLh8rcvART9fJjdrEDHQrsIz4W7lgAV3Zw4pDnFKviiYa7nDh6iPykL7OyB1Ywa0Ip6unRqvoZywF1rx2Hf_VtKs-dFlYzkd7Rev7oQFTbKof_JLmbVt06KMr7O1BRPa8dtxw7sTkGkOQJlBlJoA_eJ8Kz-HkhIw7OQHf5JSOvFSlOTVc37mpAS3dKQWKWyxPjGelyO',16.0603,108.2236,'open',60,'2026-12-17 21:04:17.024163'),
(7,'Bảo tàng Hồ Chí Minh','hanoi','history','Di tích Quốc gia đặc biệt','stars','Công trình tưởng niệm và trưng bày cuộc đời, sự nghiệp của Chủ tịch Hồ Chí Minh với hàng nghìn tài liệu, hiện vật gốc.','19 Ngọc Hà, Ba Đình, Hà Nội','08:00:00.000000','16:30:00.000000','[2, 3, 4, 6, 0]',40000,4.8,1600,'',21.0359,105.8325,'open',60,'2026-12-17 21:04:17.024180'),
(8,'Bảo tàng Thiên nhiên Việt Nam','hanoi','science','Khoa học & Tự nhiên','eco','Hành trình khám phá đa dạng sinh học, mẫu vật hóa thạch, khoáng vật và hệ sinh thái đặc trưng của các vùng miền Việt Nam.','18 Hoàng Quốc Việt, Cầu Giấy, Hà Nội','08:30:00.000000','16:30:00.000000','[1, 2, 3, 4, 5, 6]',30000,4.6,430,'',21.0464,105.8003,'open',60,'2026-12-17 21:04:17.024195'),
(9,'Bảo tàng Lịch sử TP. Hồ Chí Minh','hcm','history','Kiến trúc Đông Dương','account_balance','Tòa nhà cổ trong Thảo Cầm Viên lưu giữ hiện vật văn hóa Óc Eo, Champa, Phù Nam cùng bộ sưu tập tượng Phật châu Á.','02 Nguyễn Bỉnh Khiêm, Quận 1, TP. Hồ Chí Minh','08:00:00.000000','17:00:00.000000','[2, 3, 4, 5, 6, 0]',30000,4.7,1100,'',10.7877,106.7048,'open',60,'2026-12-17 21:04:17.024210'),
(10,'Bảo tàng Mỹ thuật TP. Hồ Chí Minh','hcm','art','Mỹ thuật & Điêu khắc','palette','Dinh thự Hứa Bổn Hòa kiến trúc Pháp – Hoa độc đáo, trưng bày mỹ thuật hiện đại, cổ vật và tranh cổ động Nam Bộ.','97A Phó Đức Chính, Quận 1, TP. Hồ Chí Minh','08:00:00.000000','17:00:00.000000','[2, 3, 4, 5, 6, 0]',30000,4.6,690,'',10.7699,106.699,'open',60,'2026-12-17 21:04:17.024225'),
(11,'Bảo tàng Đà Nẵng','danang','history','Lịch sử địa phương','history_edu','Tái hiện lịch sử hình thành vùng đất Đà Nẵng, đời sống cư dân miền biển và các dân tộc thiểu số vùng núi phía Tây.','24 Trần Phú, Hải Châu, Đà Nẵng','08:00:00.000000','17:00:00.000000','[0, 1, 2, 3, 4, 5, 6]',20000,4.5,380,'',16.0748,108.2236,'open',60,'2026-12-17 21:04:17.024239'),
(12,'Bảo tàng Ninh Bình','ninhbinh','history','Cố đô Hoa Lư','fort','Lưu giữ dấu tích kinh đô Hoa Lư thế kỷ X, gạch \"Đại Việt quốc quân thành chuyên\" và văn hóa vùng núi đá vôi Tràng An.','Đường Đinh Tiên Hoàng, TP. Ninh Bình','07:30:00.000000','17:00:00.000000','[1, 2, 3, 4, 5, 6]',20000,4.5,260,'',20.2539,105.975,'open',60,'2026-12-17 21:04:17.024267');
/*!40000 ALTER TABLE `museums` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `surveys`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `surveys` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `ticket_code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `overall` smallint(5) unsigned DEFAULT NULL CHECK (`overall` >= 0),
  `exhibits` smallint(5) unsigned DEFAULT NULL CHECK (`exhibits` >= 0),
  `staff` smallint(5) unsigned DEFAULT NULL CHECK (`staff` >= 0),
  `facilities` smallint(5) unsigned DEFAULT NULL CHECK (`facilities` >= 0),
  `comment` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `museum_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `surveys_museum_id_a4a76f73_fk_museums_id` (`museum_id`),
  KEY `surveys_ticket_code_325be679` (`ticket_code`),
  CONSTRAINT `surveys_museum_id_a4a76f73_fk_museums_id` FOREIGN KEY (`museum_id`) REFERENCES `museums` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `surveys` WRITE;
/*!40000 ALTER TABLE `surveys` DISABLE KEYS */;
INSERT INTO `surveys` VALUES
(1,'TK8B2Y0RW3','Trần Thị Bình',5,5,4,4,'Hiện vật rất đẹp, nhân viên nhiệt tình.','2026-12-18 04:00:00.000000',1);
/*!40000 ALTER TABLE `surveys` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `ticket_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `ticket_requests` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `ticket_code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `customer_name` varchar(100) NOT NULL,
  `type` varchar(10) NOT NULL,
  `new_visit_date` date DEFAULT NULL,
  `new_time_slot` varchar(20) DEFAULT NULL,
  `note` longtext NOT NULL,
  `fee` decimal(12,0) NOT NULL,
  `reason` longtext NOT NULL,
  `refund_method` varchar(20) NOT NULL,
  `bank_name` varchar(100) NOT NULL,
  `bank_account` varchar(50) NOT NULL,
  `bank_holder` varchar(100) NOT NULL,
  `refund_rate` decimal(3,2) DEFAULT NULL,
  `refund_amount` decimal(12,0) DEFAULT NULL,
  `status` varchar(10) NOT NULL,
  `processed_at` datetime(6) DEFAULT NULL,
  `staff_note` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `processed_by` bigint(20) DEFAULT NULL,
  `ticket_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ticket_requests_processed_by_acd1dee8_fk_users_id` (`processed_by`),
  KEY `ticket_requests_ticket_id_e2b11b32_fk_tickets_id` (`ticket_id`),
  KEY `ticket_requests_ticket_code_8d8baa4d` (`ticket_code`),
  CONSTRAINT `ticket_requests_processed_by_acd1dee8_fk_users_id` FOREIGN KEY (`processed_by`) REFERENCES `users` (`id`),
  CONSTRAINT `ticket_requests_ticket_id_e2b11b32_fk_tickets_id` FOREIGN KEY (`ticket_id`) REFERENCES `tickets` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `ticket_requests` WRITE;
/*!40000 ALTER TABLE `ticket_requests` DISABLE KEYS */;
INSERT INTO `ticket_requests` VALUES
(1,'TK6H7J8KL9','Đoàn Thu Hà','cancel',NULL,NULL,'',0,'Gia đình có việc đột xuất','bank','MB Bank','982019948211','DOAN THU HA',1.00,200000,'pending',NULL,'','2026-12-17 03:14:00.000000',NULL,6);
/*!40000 ALTER TABLE `ticket_requests` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `ticket_types`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `ticket_types` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `price` decimal(12,0) NOT NULL,
  `description` longtext NOT NULL,
  `active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `museum_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ticket_types_museum_id_7c900b87_fk_museums_id` (`museum_id`),
  CONSTRAINT `ticket_types_museum_id_7c900b87_fk_museums_id` FOREIGN KEY (`museum_id`) REFERENCES `museums` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `ticket_types` WRITE;
/*!40000 ALTER TABLE `ticket_types` DISABLE KEYS */;
INSERT INTO `ticket_types` VALUES
(1,'Người lớn',50000,'Từ 16 tuổi trở lên',1,'2026-12-17 21:04:17.027657',NULL),
(2,'Học sinh - Sinh viên',25000,'Xuất trình thẻ HS/SV',1,'2026-12-17 21:04:17.027673',NULL),
(3,'Trẻ em',0,'Dưới 6 tuổi',1,'2026-12-17 21:04:17.027681',NULL),
(4,'Vé đoàn (mỗi người)',35000,'Đoàn từ 15 người',1,'2026-12-17 21:04:17.027688',NULL);
/*!40000 ALTER TABLE `ticket_types` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `tickets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tickets` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `customer_name` varchar(100) NOT NULL,
  `email` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `quantity` int(10) unsigned NOT NULL CHECK (`quantity` >= 0),
  `visit_date` date NOT NULL,
  `time_slot` varchar(20) DEFAULT NULL,
  `total` decimal(12,0) NOT NULL,
  `payment_method` varchar(20) NOT NULL,
  `status` varchar(10) NOT NULL,
  `paid_at` datetime(6) DEFAULT NULL,
  `used_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `customer_id` bigint(20) DEFAULT NULL,
  `museum_id` bigint(20) NOT NULL,
  `ticket_type_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `tickets_ticket_type_id_874dd013_fk_ticket_types_id` (`ticket_type_id`),
  KEY `idx_ticket_slot` (`museum_id`,`visit_date`,`time_slot`),
  KEY `tickets_customer_id_1778b1f7_fk_customers_id` (`customer_id`),
  KEY `tickets_email_c1e860cf` (`email`),
  KEY `tickets_phone_5b7e4434` (`phone`),
  CONSTRAINT `tickets_customer_id_1778b1f7_fk_customers_id` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`id`),
  CONSTRAINT `tickets_museum_id_8c65d5c4_fk_museums_id` FOREIGN KEY (`museum_id`) REFERENCES `museums` (`id`),
  CONSTRAINT `tickets_ticket_type_id_874dd013_fk_ticket_types_id` FOREIGN KEY (`ticket_type_id`) REFERENCES `ticket_types` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tickets` WRITE;
/*!40000 ALTER TABLE `tickets` DISABLE KEYS */;
INSERT INTO `tickets` VALUES
(1,'TK7A1X9QZ2','Nguyễn Văn An','an@gmail.com','0901234567',2,'2026-12-18','08:00 - 10:00',100000,'online','paid',NULL,NULL,'2026-12-17 02:00:00.000000',1,1,1),
(2,'TK8B2Y0RW3','Trần Thị Bình','binh@gmail.com','0912345678',1,'2026-12-18','08:00 - 10:00',25000,'online','used',NULL,'2026-12-18 02:15:00.000000','2026-12-16 02:00:00.000000',NULL,1,2),
(3,'TK9C3Z1SV4','Lê Hoàng Cường','cuong@gmail.com','0987654321',3,'2026-12-20','10:00 - 12:00',150000,'online','pending',NULL,NULL,'2026-12-18 02:00:00.000000',NULL,1,1),
(4,'TK0D4A2TU5','Phạm Minh Dũng','dung@gmail.com','0934567890',1,'2026-12-15','10:00 - 12:00',0,'online','expired',NULL,NULL,'2026-12-13 02:00:00.000000',NULL,1,3),
(5,'TK5E6F7GH8','Nguyễn Văn An','an@gmail.com','0901234567',2,'2026-12-23','13:30 - 15:30',50000,'online','paid',NULL,NULL,'2026-12-17 02:00:00.000000',1,1,2),
(6,'TK6H7J8KL9','Đoàn Thu Hà','thuha.doan@gmail.com','0912443882',4,'2026-12-22','13:30 - 15:30',200000,'online','paid',NULL,NULL,'2026-12-16 02:00:00.000000',NULL,1,1),
(7,'TK7M8N9PQ1','Lê Hoàng Nam','nam.le@gmail.com','0938991002',3,'2026-12-20','08:00 - 10:00',75000,'online','paid',NULL,NULL,'2026-12-15 02:00:00.000000',NULL,1,2),
(8,'TK8R9S1TU2','Vũ Đức Minh','minh.vu@gmail.com','0971554219',2,'2026-12-24','10:00 - 12:00',100000,'online','paid',NULL,NULL,'2026-12-18 02:00:00.000000',NULL,1,1),
(9,'TK9V1W2XY3','Trần Thị Hà','ha.tran@gmail.com','0904776331',1,'2026-12-19','15:30 - 17:00',50000,'online','pending',NULL,NULL,'2026-12-18 02:00:00.000000',NULL,1,1);
/*!40000 ALTER TABLE `tickets` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `time_slots`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `time_slots` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `slot` varchar(20) NOT NULL,
  `capacity` int(10) unsigned NOT NULL CHECK (`capacity` >= 0),
  `locked` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `museum_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_time_slot` (`museum_id`,`date`,`slot`),
  CONSTRAINT `time_slots_museum_id_461b3e44_fk_museums_id` FOREIGN KEY (`museum_id`) REFERENCES `museums` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `time_slots` WRITE;
/*!40000 ALTER TABLE `time_slots` DISABLE KEYS */;
/*!40000 ALTER TABLE `time_slots` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `role` varchar(20) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `status` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `phone` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES
(1,'admin','pbkdf2_sha256$1000000$Oc7R7kaBDQQlYMFBmFfIta$d7MXtDdvkfrfZmYzy2VuJHgFguLBdVPLjYN77wy4NLE=','Lê An','an.le@baotangdisan.vn','admin',1,'active','2026-09-09 01:00:00.000000',NULL,'0903111222'),
(2,'staff','pbkdf2_sha256$1000000$1uys9z5CQgkjPmwS1uck5H$Q9a/mhtt5BxfhLKgp+qQHiTjhPyQwe7D0BTEh/a7svw=','Trần Đức Hải','hai.tran@baotangdisan.vn','staff',1,'active','2026-09-10 01:00:00.000000',NULL,'0903222333'),
(3,'manager','pbkdf2_sha256$1000000$654gJIxptYi11mtQJH2DTf$gZEYKGnFuBqAmEV60LJjDDIHfRT3Yu0Iz71qm3aKVkM=','Nguyễn Thị Mai','mai.nguyen@baotangdisan.vn','manager',1,'active','2026-09-11 01:00:00.000000',NULL,'0903333444'),
(4,'linh.vu','pbkdf2_sha256$1000000$1uys9z5CQgkjPmwS1uck5H$Q9a/mhtt5BxfhLKgp+qQHiTjhPyQwe7D0BTEh/a7svw=','Vũ Tuấn Linh','linh.vu@baotangdisan.vn','staff',1,'locked','2026-09-12 01:00:00.000000',NULL,'0903666777');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `visitor_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `visitor_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_name` varchar(200) NOT NULL,
  `leader_name` varchar(100) NOT NULL,
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `email` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  `size` int(10) unsigned NOT NULL CHECK (`size` >= 0),
  `visit_date` date NOT NULL,
  `time_slot` varchar(20) DEFAULT NULL,
  `guide_required` tinyint(1) NOT NULL,
  `note` longtext NOT NULL,
  `status` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `approved_by` bigint(20) DEFAULT NULL,
  `museum_id` bigint(20) NOT NULL,
  `processed_at` datetime(6) DEFAULT NULL,
  `staff_note` longtext NOT NULL,
  `visited_at` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `visitor_groups_approved_by_14c8c3f1_fk_users_id` (`approved_by`),
  KEY `visitor_groups_museum_id_e8ce62ff_fk_museums_id` (`museum_id`),
  KEY `visitor_groups_phone_68464e03` (`phone`),
  KEY `visitor_groups_email_f4b9c7af` (`email`),
  CONSTRAINT `visitor_groups_approved_by_14c8c3f1_fk_users_id` FOREIGN KEY (`approved_by`) REFERENCES `users` (`id`),
  CONSTRAINT `visitor_groups_museum_id_e8ce62ff_fk_museums_id` FOREIGN KEY (`museum_id`) REFERENCES `museums` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `visitor_groups` WRITE;
/*!40000 ALTER TABLE `visitor_groups` DISABLE KEYS */;
INSERT INTO `visitor_groups` VALUES
(1,'Trường THPT Chu Văn An','Cô Hoa','0909111222','hoa@cva.edu.vn',40,'2026-12-23','08:00 - 10:00',1,'Cần thuyết minh tiếng Việt','approved','2026-12-15 01:00:00.000000',NULL,1,NULL,'',NULL),
(2,'Đoàn du lịch Sài Gòn Tourist','Anh Tuấn','0909333444','tuan@sgt.vn',25,'2026-12-19','10:00 - 12:00',1,'Khách nước ngoài, cần thuyết minh tiếng Anh','pending','2026-12-17 01:00:00.000000',NULL,1,NULL,'',NULL);
/*!40000 ALTER TABLE `visitor_groups` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

