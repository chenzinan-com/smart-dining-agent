-- MySQL dump 10.13  Distrib 8.0.23, for Win64 (x86_64)
--
-- Host: localhost    Database: menu
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `menu`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `menu` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `menu`;

--
-- Table structure for table `menu_items`
--

DROP TABLE IF EXISTS `menu_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu_items` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '菜品ID',
  `dish_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '菜品名称',
  `price` decimal(8,2) NOT NULL COMMENT '价格',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '菜品描述',
  `category` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '菜品分类',
  `spice_level` tinyint DEFAULT '0' COMMENT '辣度等级',
  `flavor` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '口味特点',
  `main_ingredients` text COLLATE utf8mb4_unicode_ci COMMENT '主要食材',
  `cooking_method` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '烹饪方法',
  `is_vegetarian` tinyint(1) DEFAULT '0' COMMENT '是否素食',
  `allergens` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '过敏原信息',
  `is_available` tinyint(1) DEFAULT '1' COMMENT '是否可供应',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `reservation_order`
--

DROP TABLE IF EXISTS `reservation_order`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservation_order` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '预订单ID',
  `num_people` int NOT NULL COMMENT '客人人数',
  `num_children` int NOT NULL COMMENT '儿童人数',
  `arrival_time` datetime NOT NULL COMMENT '到达时间',
  `seat_preference` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '座位偏好',
  `main_dish_preference` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '主菜偏好',
  `other_comments` text COLLATE utf8mb4_unicode_ci COMMENT '其他备注需求',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping events for database 'menu'
--

--
-- Dumping routines for database 'menu'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-02 14:33:34

-- Demo menu seed data

-- MySQL dump 10.13  Distrib 8.0.23, for Win64 (x86_64)
--
-- Host: localhost    Database: menu
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Dumping data for table `menu_items`
--

LOCK TABLES `menu_items` WRITE;
/*!40000 ALTER TABLE `menu_items` DISABLE KEYS */;
INSERT INTO `menu_items` VALUES (1,'麻婆豆腐',38.00,'麻辣鲜香的经典川�?,'川菜',3,'麻辣','豆腐,豆瓣�?花椒,牛肉�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(2,'水煮�?,68.00,'鱼肉嫩滑，麻辣过�?,'川菜',3,'麻辣','鱼片,豆芽,干辣�?花椒','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(3,'回锅�?,48.00,'肥而不腻，咸香下饭','川菜',2,'咸香','五花�?蒜苗,豆瓣�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(4,'宫保鸡丁',42.00,'酸甜微辣，鸡肉嫩�?,'川菜',2,'酸甜微辣','鸡胸�?花生,干辣�?花椒','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(5,'鱼香肉丝',36.00,'咸甜酸辣兼备','川菜',2,'鱼香','猪肉,木�?胡萝�?青椒','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(6,'酸菜�?,58.00,'酸辣开胃，鱼肉鲜美','川菜',2,'酸辣','鱼片,酸菜,泡椒','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(7,'夫妻肺片',32.00,'麻辣鲜香，开胃凉�?,'川菜',3,'麻辣','牛腱,牛肚,花生','凉拌',0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(8,'担担�?,22.00,'麻辣味浓，香气扑�?,'川菜',3,'麻辣','猪肉�?面条,花生,葱花','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(9,'辣子�?,52.00,'外酥里嫩，麻辣鲜�?,'川菜',3,'麻辣','鸡腿�?干辣�?花椒','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(10,'毛血�?,68.00,'麻辣鲜香，配料丰�?,'川菜',3,'麻辣','鸭血,毛肚,火腿,豆芽,豆皮','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(11,'红油抄手',18.00,'红油麻辣，皮薄馅�?,'川菜',3,'麻辣','猪肉,面粉,葱花,辣椒�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(12,'干锅牛蛙',78.00,'香辣入味，肉质嫩�?,'川菜',3,'香辣','牛蛙,土豆,莲藕,洋葱','干锅',0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(13,'青椒肉丝',32.00,'家常小炒，清新鲜�?,'家常�?,0,'鲜香','猪肉,青椒,姜蒜','�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(14,'番茄炒蛋',22.00,'酸甜可口，营养丰�?,'家常�?,0,'酸甜','番茄,鸡蛋,�?�?,'�?,1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(15,'红烧�?,58.00,'肥而不腻，入口即化','家常�?,0,'咸甜','五花�?老抽,冰糖,�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(16,'清炒时蔬',18.00,'清爽健康，保留原�?,'家常�?,0,'清淡','青菜,�?�?,'�?,1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(17,'糖醋排骨',48.00,'酸甜适口，外酥里�?,'家常�?,0,'酸甜','排骨,�?�?番茄�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(18,'扬州炒饭',28.00,'粒粒分明，配料丰�?,'主食',0,'咸香','米饭,鸡蛋,虾仁,青豆,胡萝�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(19,'蛋炒�?,15.00,'简单美味，经典主食','主食',0,'咸香','米饭,鸡蛋,葱花','�?,1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(20,'鸡蛋�?,18.00,'清淡爽口，温暖舒�?,'主食',0,'清淡','面条,鸡蛋,青菜','�?,1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(21,'小笼�?,32.00,'皮薄汁多，鲜美可�?,'点心',0,'鲜香','猪肉,面粉,�?�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(22,'生煎�?,28.00,'底部焦脆，肉馅多�?,'点心',0,'鲜香','猪肉,面粉,芝麻,�?,'�?,0,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(23,'冰粉',12.00,'清凉爽口，解辣神�?,'甜品',0,'�?,'冰粉,红糖,葡萄�?花生','冷制',1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(24,'豆花',15.00,'滑嫩香甜，入口即�?,'甜品',0,'�?,'豆花,红糖,姜汁','冷制',1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(25,'奶茶',18.00,'浓郁香滑，经典饮�?,'饮品',0,'�?,'红茶,牛奶,�?,'冲调',1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53'),(26,'酸梅�?,12.00,'酸甜解暑，生津止�?,'饮品',0,'酸甜','乌梅,桂花,冰糖','�?,1,NULL,1,'2026-07-01 04:49:53','2026-07-01 04:49:53');
/*!40000 ALTER TABLE `menu_items` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-02 14:33:42
