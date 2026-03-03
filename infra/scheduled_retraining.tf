############################################
# ECS Scheduled Retraining Task (MLOps)
############################################

resource "aws_cloudwatch_event_rule" "retraining_schedule" {
  name                = "${var.project_name}-retraining-schedule"
  description         = "Scheduled retraining job"
  schedule_expression = "cron(0 2 ? * SUN *)" # Every Sunday 2 AM UTC
}

resource "aws_ecs_task_definition" "retraining_task" {
  family                   = "${var.project_name}-retraining"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.ecs_task_execution_role.arn

  container_definitions = jsonencode([{
    name  = "${var.project_name}-retraining"
    image = "${aws_ecr_repository.app.repository_url}:${var.image_tag}"
    command = ["python", "jobs/run_retraining.py"]
    environment = [
      { name = "DATABASE_URL", value = "postgresql://${var.db_username}:${var.db_password}@${aws_db_instance.postgres.address}:5432/postgres" },
      { name = "MODEL_BUCKET", value = aws_s3_bucket.model_bucket.bucket }
    ]
  }])
}

resource "aws_cloudwatch_event_target" "retraining_target" {
  rule      = aws_cloudwatch_event_rule.retraining_schedule.name
  target_id = "ecs-retraining"
  arn       = aws_ecs_cluster.cluster.arn
  role_arn  = aws_iam_role.ecs_task_execution_role.arn

  ecs_target {
    task_definition_arn = aws_ecs_task_definition.retraining_task.arn
    launch_type         = "FARGATE"

    network_configuration {
      subnets          = data.aws_subnets.default_public.ids
      security_groups  = [aws_security_group.ecs_sg.id]
      assign_public_ip = true
    }
  }
}

resource "aws_lambda_permission" "allow_events" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  principal     = "events.amazonaws.com"
  function_name = ""
}