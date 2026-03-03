resource "aws_ecs_cluster" "cluster" {
  name = var.project_name
}

resource "aws_ecs_task_definition" "task" {
  family                   = var.project_name
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.ecs_task_execution_role.arn

  container_definitions = jsonencode([{
    name  = var.project_name
    image = "${aws_ecr_repository.app.repository_url}:${var.image_tag}"
    portMappings = [{
      containerPort = 8000
      hostPort      = 8000
    }]
    environment = [
      { name = "DATABASE_URL", value = "postgresql://${var.db_username}:${var.db_password}@${aws_db_instance.postgres.address}:5432/postgres" },
      { name = "SECRET_KEY", value = var.jwt_secret_key },
      { name = "STRIPE_SECRET_KEY", value = var.stripe_secret_key },
      { name = "STRIPE_PRICE_ID", value = var.stripe_price_id },
      { name = "MODEL_BUCKET", value = aws_s3_bucket.model_bucket.bucket }
    ]
  }])
}

resource "aws_ecs_service" "service" {
  name            = var.project_name
  cluster         = aws_ecs_cluster.cluster.id
  task_definition = aws_ecs_task_definition.task.arn
  desired_count   = 1
  launch_type     = "FARGATE"

  depends_on = [aws_lb_listener.http]

  network_configuration {
    assign_public_ip = true
    subnets          = data.aws_subnets.default_public.ids
    security_groups  = [aws_security_group.ecs_sg.id]
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.tg.arn
    container_name   = var.project_name
    container_port   = 8000
  }
}
