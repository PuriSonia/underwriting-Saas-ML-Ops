variable "aws_region" {
  default = "eu-west-2"
}

variable "project_name" {
  default = "underwriting-mlops"
}

variable "db_username" {}
variable "db_password" {}
variable "stripe_secret_key" {}
variable "stripe_price_id" {}
variable "jwt_secret_key" {}

variable "image_tag" {
  description = "Docker image tag to deploy from ECR"
  default     = "latest"
}
