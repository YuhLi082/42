/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   codexion.h                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42.fr>                +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:59:34 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/24 17:45:19 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef CODEXION_H
# define CODEXION_H

# include <pthread.h>
# include <stdio.h>
# include <stdlib.h>
# include <string.h>
# include <sys/time.h>
# include <unistd.h>

# define POLICY_FIFO 0
# define POLICY_EDF  1

typedef struct s_sim	t_sim;
typedef struct s_req	t_req;
typedef struct s_coder	t_coder;

typedef struct s_cfg
{
	int		number_of_coders;
	long	time_to_burnout;
	long	time_to_compile;
	long	time_to_debug;
	long	time_to_refactor;
	int		compiles_required;
	long	dongle_cooldown;
	int		scheduler;
}	t_cfg;

typedef struct s_req
{
	t_coder		*coder;
	long		seq;
	long		deadline;
	int			granted;
	int			cancelled;
}	t_req;

typedef struct s_coder
{
	int			id;
	pthread_t	thread;
	t_sim		*sim;
	long		last_compile_start;
	int			compile_count;
	int			done;
	t_req		*request;
	t_req		req_storage;
}	t_coder;

typedef struct s_heap
{
	t_req	**items;
	int		size;
	int		capacity;
}	t_heap;

typedef struct s_dongle
{
	t_coder			*owner;
	long			cooldown_until;
	pthread_mutex_t	mutex;
	t_heap			queue;
}	t_dongle;

typedef struct s_sim
{
	t_coder			*coder;
	t_dongle		*dongle;
	t_cfg			cfg;
	long			begin_time;
	int				stop;
	pthread_mutex_t	mutex;
	pthread_cond_t	cond;
	pthread_t		monitor;
	pthread_mutex_t	log_mutex;
	long			next_seq;
	int				monitor_started;
	int				coder_threads_started;
}	t_sim;

int		parse_args(int argc, char **argv, t_cfg *cfg);
long	now_ms(void);
long	elapsed_ms(t_sim *sim);
void	log_state(t_sim *sim, int id, const char *msg);
void	ms_sleep(t_sim *sim, long duration);
int		init_sim(t_sim *sim, t_cfg cfg);
void	destroy_sim(t_sim *sim);
void	*monitor_routine(void *arg);
int		heap_init(t_heap *heap, int capacity);
void	heap_destroy(t_heap *heap);
int		heap_push(t_heap *heap, t_req *req);
t_req	*heap_pop_raw(t_heap *heap, t_sim *sim);
t_req	*heap_peek_valid(t_heap *heap, t_sim *sim);
t_req	*heap_pop_valid(t_heap *heap, t_sim *sim);
void	schedule_requests(t_sim *sim);
void	*coder_routine(void *arg);
int		acquire_dongles(t_coder *coder);
void	release_dongles(t_coder *coder);
void	check_all_done(t_coder *coder);
int		handle_cancel(t_sim *sim, t_coder *coder, t_req *req);
void	build_request(t_coder *coder, t_req *req, int *left, int *right);
void	wait_for_grant(t_sim *sim, t_req *req);
int		wait_single_coder(t_sim *sim);

#endif
