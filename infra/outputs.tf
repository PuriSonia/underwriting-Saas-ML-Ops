output "ecr_repository_url" {
  value = aws_ecr_repository.app.repository_url
}

output "rds_endpoint" {
  value = aws_db_instance.postgres.address
}

output "model_bucket_name" {
  value = aws_s3_bucket.model_bucket.bucket
}

output "alb_dns_name" { value = aws_lb.alb.dns_name }
output "app_url" { value = "http://${aws_lb.alb.dns_name}" }
output "ecr_repo" { value = aws_ecr_repository.app.repository_url }
