run "staging_defaults" {
  command = plan
  assert {
    condition     = output.replicas == 1
    error_message = "staging should run 1 replica"
  }
}

run "prod" {
  command = plan
  variables {
    environment = "prod"
  }
  assert {
    condition     = output.replicas == 3
    error_message = "prod should run 3 replicas"
  }
}

run "rejects_unknown_env" {
  command = plan
  variables {
    environment = "dev"
  }
  expect_failures = [var.environment]
}
